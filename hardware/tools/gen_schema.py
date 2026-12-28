import sys,uuid,copy,json,os
from kicad_lib import lib
G=2.54; out=sys.argv[1]; os.makedirs(out,exist_ok=True)
n=[0]
def uid():
    n[0]+=1; return str(uuid.uuid5(uuid.NAMESPACE_URL,'porch_light/%d'%n[0]))
ROOT=uid()
f=lambda v:('%.4f'%v).rstrip('0').rstrip('.') if v else '0'
def ser(x,d=0):
    if isinstance(x,str):return x
    if all(isinstance(i,str) for i in x):return '('+' '.join(x)+')'
    return '('+' '.join(i for i in x if isinstance(i,str))+''.join('\n'+'\t'*(d+1)+ser(i,d+1) for i in x if not isinstance(i,str))+'\n'+'\t'*d+')'
def txt(s):return '"'+s.replace('"','\\"').replace('\n','\\n')+'"'
# --- simboli di progetto
def eff(sz=1.27,just=None,hide=False):
    return f'(effects (font (size {sz} {sz}))'+(f' (justify {just})' if just else '')+')'
def custom(name,ref,desc,box,pins):
    w,t,b=box
    s=f'(symbol "{name}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)\n'
    for k,v,y,h in(('Reference',ref,t+1.27,0),('Value',name,b-1.27,0),('Footprint','',0,1),('Datasheet','',0,1),('Description',desc,0,1)):
        s+=f'(property "{k}" {txt(v)} (at 0 {f(y)} 0) {"(hide yes) " if h else ""}{eff()})\n'
    s+=f'(symbol "{name}_0_1" (rectangle (start {f(-w)} {f(t)}) (end {f(w)} {f(b)}) (stroke (width 0.254) (type default)) (fill (type background))))\n(symbol "{name}_1_1"\n'
    for num,nm,ty,x,y,a in pins:
        s+=f'(pin {ty} line (at {f(x*G)} {f(y*G)} {a}) (length 2.54) (name "{nm}" {eff()}) (number "{num}" {eff()}))\n'
    return s+'))'
P=[(1,'5V','power_in'),(2,'GND','power_in'),(3,'3V3','power_out')]+[(4+i,'GP%d'%g,'bidirectional') for i,g in enumerate((29,28,27,26,15,14))]
pins=[(24-a,b,c,-6,4-i,0) for i,(a,b,c) in enumerate(P)]
pins+=[(14-i,'GP%d'%(13-i),'bidirectional',-2+i,-7,90) for i in range(5)]
pins+=[(1+i,'GP%d'%i,'bidirectional',6,4-i,180) for i in range(9)]
CUST={'RP2040-Zero':custom('RP2040-Zero','U','Waveshare RP2040-Zero, vista dall alto con USB in alto',(5*G,5.5*G,-6*G),pins),
'LED_Strip_SK6812_RGBCW':custom('LED_Strip_SK6812_RGBCW','LED','Strip SK6812 RGBCW 5V, 18 LED (30 cm a 60 LED/m)',(5*G,3*G,-3*G),
 [(1,'DIN','input',-6,0,0),(2,'5V','power_in',0,4,270),(3,'GND','power_in',0,-4,90),(4,'DOUT','output',6,0,180)]),
'IRM-30-5':custom('IRM-30-5','U','Mean Well IRM-30-5, alimentatore isolato 85-305 Vac / 5 V 6 A, Classe II',(5*G,2.5*G,-2.5*G),
 [(1,'AC/L','passive',-6,1,0),(2,'AC/N','passive',-6,-1,0),(3,'-V','power_out',6,-1,180),(4,'+V','power_out',6,1,180)])}
from kicad_lib import parse
open(out+'/porch_light.kicad_sym','w',encoding='utf8',newline='\n').write('(kicad_symbol_lib (version 20251024) (generator "porch_light") (generator_version "10.0")\n'+'\n'.join(CUST.values())+'\n)\n')
open(out+'/sym-lib-table','w',newline='\n').write('(sym_lib_table\n  (version 7)\n  (lib (name "porch_light")(type "KiCad")(uri "${KIPRJMOD}/porch_light.kicad_sym")(options "")(descr "Simboli di PORCH_LIGHT"))\n)\n')
json.dump({"meta":{"filename":"porch_light.kicad_pro","version":3}},open(out+'/porch_light.kicad_pro','w'),indent=2)
used={}; cache={}
def getsym(l,nm):
    k=l+':'+nm
    if k in used:return used[k]
    if l=='porch_light':s=parse(CUST[nm])
    else:
        d=cache.setdefault(l,lib(l)); s=copy.deepcopy(d[nm])
        e=[x for x in s if x[0]=='extends']
        if e:
            b=copy.deepcopy(d[e[0][1].strip('"')]); old=b[1].strip('"')
            pr={x[1]:x for x in s if x[0]=='property'}
            b=[pr.pop(x[1],x) if x[0]=='property' else x for x in b]
            for u in b:
                if u[0]=='symbol':u[1]=u[1].replace(old+'_',nm+'_')
            s=b
    s[1]=f'"{k}"'; used[k]=s; return s
body=[]; ends=[]; wires=[]; cnt={}
def prop(k,v,x,y,a=0,hide=False,just=None,sz=1.27):
    return f'(property "{k}" {txt(v)} (at {f(x*G)} {f(y*G)} {a}) {"(hide yes) " if hide else ""}(show_name no) (do_not_autoplace no) {eff(sz,just)})'
def sym(l,nm,ref,val,x,y,rot=0,unit=1,rp=None,vp=None,dnp=False,just=None,hideref=False,fp='',ob=True,mir=False):
    s=getsym(l,nm)
    rp=rp or(0,-2); vp=vp or(0,2)
    ds=[q[2] for q in s if q[0]=='property' and q[1]=='"Datasheet"'][0].strip('"')
    pn=[]
    for u in s:
        if u[0]=='symbol' and u[1].strip('"').split('_')[-2] in('0',str(unit)):
            for p in u:
                if p[0]=='pin':
                    a=[q for q in p if q[0]=='at'][0]; px,py=float(a[1])/G,float(a[2])/G
                    px,py={0:(px,py),90:(-py,px),180:(-px,-py),270:(py,-px)}[rot]
                    if mir:px=-px
                    ends.append((round(x+px,3),round(y-py,3)))
                    pn.append([q for q in p if q[0]=='number'][0][1])
    body.append(f'(symbol (lib_id "{l}:{nm}") (at {f(x*G)} {f(y*G)} {rot}) {"(mirror y)" if mir else ""} (unit {unit}) (body_style 1) (exclude_from_sim no) (in_bom yes) (on_board {"yes" if ob else "no"}) (in_pos_files yes) (dnp {"yes" if dnp else "no"}) (uuid "{uid()}")\n'
     +prop('Reference',ref,x+rp[0],y+rp[1],rot%180,hideref,just)+'\n'+prop('Value',val,x+vp[0],y+vp[1],rot%180,False,just)+'\n'
     +prop('Footprint',fp,x,y,0,True)+'\n'+prop('Datasheet',ds,x,y,0,True)+'\n'
     +'\n'.join(f'(pin {q} (uuid "{uid()}"))' for q in pn)
     +f'\n(instances (project "porch_light" (path "/{ROOT}" (reference "{ref}") (unit {unit})))))')
def pw(nm,x,y,rot=0):
    cnt['p']=cnt.get('p',0)+1
    flag=nm=='PWR_FLAG'
    d=1.6 if (nm=='GND')!=(rot==180) else -1.6
    sym('power',nm,('#FLG%02d' if flag else '#PWR%02d')%cnt['p'],nm,x,y,rot,vp=(0,d),hideref=True)
def w(*p):
    for a,b in zip(p,p[1:]):
        wires.append((a,b)); ends.extend((a,b))
        body.append(f'(wire (pts (xy {f(a[0]*G)} {f(a[1]*G)}) (xy {f(b[0]*G)} {f(b[1]*G)})) (stroke (width 0) (type default)) (uuid "{uid()}"))')
def lab(t,x,y,rot=0):
    body.append(f'(label {txt(t)} (at {f(x*G)} {f(y*G)} {rot}) {eff(1.27,("left" if rot==0 else "right")+" bottom")} (uuid "{uid()}"))')
def nc(x,y):body.append(f'(no_connect (at {f(x*G)} {f(y*G)}) (uuid "{uid()}"))')
def note(t,x,y,sz=1.5):body.append(f'(text {txt(t)} (exclude_from_sim no) (at {f(x*G)} {f(y*G)} 0) {eff(sz,"left top")} (uuid "{uid()}"))')
# --- alimentazione
note('ALIMENTAZIONE 5 V',6,6,2.5)
# --- alimentatore da rete
note('ALIMENTATORE 230 V~ -> 5 V',50,34,2.5)
sym('Connector','Screw_Terminal_01x02','J7','230 V~',51,39,rp=(0,-1.5),vp=(0,2.6),fp='porch_light:CamdenBoss_CTB0202-2_P10.00mm',mir=True)
w((53,39),(56.5,39)); lab('230V_L',53,39); sym('Device','Fuse','F3','T1A H 250V',58,39,90,fp='Fuse:Fuseholder_Cylinder-5x20mm_Schurter_FPG4_Vertical_Closed',rp=(0,-1.2),vp=(0,1.2))
w((59.5,39),(63,39)); lab('230V_LF',59.5,39); w((53,40),(53,41),(63,41)); lab('230V_N',60.5,41)
sym('porch_light','IRM-30-5','U3','IRM-30-5',69,40,fp='porch_light:MeanWell_IRM-30_THT',rp=(0,-3.2),vp=(0,3.2))
w((75,39),(77,39)); pw('+5V',77,39); w((75,41),(77,41)); pw('GND',77,41)
# --- morsetti SMD
TT=lambda n:'TerminalBlock_Phoenix:TerminalBlock_Phoenix_PTSM-0,5-%d-2,5-V-SMD_1x0%d-1MP_P2.50mm_Vertical'%(n,n)
T3=TT(3)
w((13,13),(15,13),(19,13),(21,13),(22.5,13))
pw('+5V',13,13)
sym('Device','C_Polarized','C1','1000uF 10V',15,14.5,fp='Capacitor_SMD:CP_Elec_10x10.5',rp=(1.2,-.5),vp=(1.2,.5),just='left')
pw('GND',15,16)
w((21,13),(21,18),(22.5,18))
for i,(c,y) in enumerate((('SX',13),('DX',18))):
    sym('Device','Fuse','F%d'%(i+1),'2A',24,y,90,fp='Fuse:Fuseholder_Cylinder-5x20mm_Schurter_OGN-SMD_Horizontal_Open',rp=(0,-1.2),vp=(0,1.2))
    w((25.5,y),(28,y),(34,y)); pw('PWR_FLAG',28,y); lab('+5V_'+c,34,y,180)
# --- controller
note('CONTROLLER',46,6,2.5)
sym('porch_light','RP2040-Zero','U1','RP2040-Zero',56,20,fp='porch_light:RP2040-Zero_Castellated',rp=(0,-6.2),vp=(5.5,6.7))
w((50,16),(48,16),(47,16)); pw('PWR_FLAG',48,16); sym('Jumper','Jumper_2_Open','JP3','5V MCU',45,16,rp=(0,-1.2),vp=(-1,1.2),fp='Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical_SMD_Pin1Left'); w((43,16),(41,16)); pw('+5V',41,16); w((50,17),(47,17)); pw('GND',47,17)
for y in range(18,23):nc(50,y)
for x in range(54,59):nc(x,27)
for y,t in((23,'DATA_3V3_DX'),(24,'DATA_3V3_SX')):w((50,y),(44,y)); lab(t,44,y)
R=['SX1','SX3','DX1','DX2','DX4','SX2A','SX2B','DX3A','DX3B']
for i,r in enumerate(R):w((62,16+i),(67,16+i)); lab('REED_'+r,67,16+i,180)
# --- traslatore
note('ADATTATORE DI LIVELLO 3,3 V -> 5 V',82,6,2.5)
for i,(c,y) in enumerate((('SX',14),('DX',22))):
    sym('74xx','74AHCT125','U2','74AHCT125',92,y,unit=i+1,fp='Package_SO:SOIC-14_3.9x8.7mm_P1.27mm',rp=(2.2,-2),vp=(3.4,2))
    w((82,y),(89,y)); lab('DATA_3V3_'+c,82,y); pw('GND',92,y+2.5)
    w((95,y),(98.5,y)); sym('Device','R','R%d'%(i+1),'330',100,y,90,fp='Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder',rp=(0,-1),vp=(0,1.1))
    w((101.5,y),(107,y)); lab('DATA_'+c,107,y,180)
for i,y in((3,30),(4,38)):
    sym('74xx','74AHCT125','U2','74AHCT125',92,y,unit=i,fp='Package_SO:SOIC-14_3.9x8.7mm_P1.27mm',rp=(2.2,-2),vp=(3.4,2))
    w((89,y),(86,y)); pw('GND',86,y); pw('GND',92,y+2.5); nc(95,y)
sym('74xx','74AHCT125','U2','74AHCT125',118,20,unit=5,fp='Package_SO:SOIC-14_3.9x8.7mm_P1.27mm',rp=(-3.4,-3.5),vp=(-5,3.6))
w((118,15),(118,14),(124,14),(124,18.5)); w((118,25),(118,26),(124,26),(124,21.5)); pw('+5V',118,14); pw('GND',118,26)
sym('Device','C','C2','100nF',124,20,fp='Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder',rp=(1.2,-.5),vp=(1.2,.5),just='left')
# --- reed
note('SENSORI REED (chiusi con anta chiusa)',6,28,2.5)
def reeds(x,names,first,dnp):
    ys=[33+3.5*i for i in range(len(names))]
    for i,(r,y) in enumerate(zip(names,ys)):
        sym('Switch','SW_Reed','SW%d'%(first+i),r,x,y,rp=(-1.2,-1.1),vp=(1.2,-1.1),dnp=dnp,ob=False)
        w((x-8,y),(x-2,y)); lab('REED_'+r,x-8,y); w((x+2,y),(x+4,y))
    for a,b in zip(ys,ys[1:]):w((x+4,a),(x+4,b))
    w((x+4,ys[-1]),(x+4,ys[-1]+1)); pw('GND',x+4,ys[-1]+1)
reeds(16,R[:5],1,False); reeds(42,R[5:],6,True)
note('Cassetti: opzionali (DNP)',34,30,1.5)
# --- morsetti
note('MORSETTI SULLA SCHEDA',130,6,2.5)
for ref,nm,y0,qs in(('J4','REED SX',10,('SX1','SX2A','SX2B','SX3')),('J5','REED DX1-DX2',24,('DX1','DX2')),('J6','REED DX3-DX4',34,('DX3A','DX3B','DX4'))):
    m=2*len(qs); off=m//2-1
    sym('Connector','Screw_Terminal_01x0%d'%m,ref,nm,141,y0+off,rp=(1.3,-off),vp=(1.3,1-off),just='left',fp=TT(m))
    for i,q in enumerate(qs):
        y=y0+2*i
        w((139,y),(129,y)); lab('REED_'+q,129,y); w((139,y+1),(137,y+1))
        if i:w((137,y-1),(137,y+1))
    w((137,y0+m-1),(137,y0+m)); pw('GND',137,y0+m)
for i,c in enumerate(('SX','DX')):
    y=12+8*i
    sym('Connector','Screw_Terminal_01x03','J%d'%(2+i),'STRIP '+c,158,y,rp=(-.5,-2.2),vp=(-.5,2.5),fp=T3)
    w((156,y-1),(149,y-1)); lab('+5V_'+c,149,y-1); w((156,y),(149,y)); lab('DATA_'+c,149,y); w((156,y+1),(154,y+1)); pw('GND',154,y+1)
# --- strip
def chain(c,y,zones,led,jp):
    note('COLONNA '+('SINISTRA' if c=='SX' else 'DESTRA')+' (catena dall\'alto in basso)',6,y-9,2.5)
    xs=[22+24*i for i in range(len(zones))]
    w((8,y-5),*[(x,y-5) for x in xs]); lab('+5V_'+c,8,y-5)
    w((8,y),(16,y)); lab('DATA_'+c,8,y)
    for i,(x,(z,opt)) in enumerate(zip(xs,zones)):
        w((x,y-5),(x,y-4)); pw('GND',x,y+4)
        sym('porch_light','LED_Strip_SK6812_RGBCW','LED%d'%(led+i),z,x,y,rp=(-3.8,-3.6),vp=(3.2,-3.6),dnp=opt,ob=False)
        if i+1<len(xs):w(*((x+6,y),(x+8,y),(x+16,y),(x+18,y)) if 0 else ((x+6,y),(x+18,y)))
        if opt:
            w((x-8,y),(x-8,y+8),(x-2,y+8)); w((x+2,y+8),(x+8,y+8),(x+8,y))
            sym('Jumper','Jumper_2_Open',jp,'Ponte: solo senza '+z.split()[0],x,y+8,rp=(0,-1.2),vp=(0,1.3),ob=False)
    nc(xs[-1]+6,y)
chain('SX',61,[('SX1 anta',0),('SX2 cassetti',1),('SX3 anta',0)],1,'JP1')
chain('DX',88,[('DX1 anta',0),('DX2 anta',0),('DX3 cassetti',1),('DX4 anta',0)],4,'JP2')
note('NOTE\n\n1. 230 V~: PERICOLO DI MORTE. Aprire la scatola solo a\n    spina staccata. USB solo con spina staccata e JP3 tolto.\n\n2. Cassetti opzionali (DNP): LED2, LED6, SW6-SW9.\n    Senza la strip: chiudere il ponte JP1 / JP2.\n    Con la strip: togliere il ponte e mettere True\n    in firmware/config.py.\n\n3. Reed: contatto chiuso con il magnete vicino.\n    Pull-up interni di U1, nessuna resistenza esterna.\n\n4. R1 e R2 vicine a U2, C2 sui pin 14 e 7 di U2.\n\n5. Ogni strip LEDx: 30 cm, 18 LED.\n\n6. Cavo: 0,5 mm2 per 5 V e GND, 0,22 mm2 per dati e reed.\n\n7. Strip, reed, JP1 e JP2 sono fuori dalla scheda.\n\n8. Rete: 8 mm da tutto il resto (porch_light.kicad_dru).\n    Cavo 2x0,75 mm2 con fermacavo, scatola isolante.',108,48,1.8)
# giunzioni
for p in sorted(set(ends)):
    k=ends.count(p)
    for a,b in wires:
        if p not in(a,b) and ((a[0]==b[0]==p[0] and min(a[1],b[1])<p[1]<max(a[1],b[1])) or (a[1]==b[1]==p[1] and min(a[0],b[0])<p[0]<max(a[0],b[0]))):k+=2
    if k>=3:body.append(f'(junction (at {f(p[0]*G)} {f(p[1]*G)}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')
sch=f'(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "{ROOT}") (paper "A3")\n(title_block (title "PORCH_LIGHT 230V - Illuminazione Kallax") (date "2026-12-28") (rev "3") (comment 1 "Variante con alimentatore da rete IRM-30-5"))\n(lib_symbols '+'\n'.join(ser(s) for s in used.values())+')\n'+'\n'.join(body)+'\n(sheet_instances (path "/" (page "1"))) (embedded_fonts no))\n'
open(out+'/porch_light.kicad_sch','w',encoding='utf8',newline='\n').write(sch)
