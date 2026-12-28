import pcbnew,functools,sys,os,heapq,math,random,time
T0=time.time()
import numpy as np
import xml.etree.ElementTree as ET
H=sys.argv[1]; FP=os.environ['KICAD10_FOOTPRINT_DIR']; W,HH=100,118; OX,OY=50,50
mm=pcbnew.FromMM; V=lambda x,y:pcbnew.VECTOR2I(mm(x+OX),mm(y+OY))
PL={'J2':(32,5.5,0),'J3':(48.5,5.5,0),'F1':(22,19.5,0),'F2':(22,32,0),'C1':(17,43.3,0),
'U2':(57,20,0),'C2':(60.52,13.2,0),'R1':(50.5,18.73,180),'R2':(50.5,22.54,180),'JP3':(60,5,0),'U1':(75.2,11.75,0),
'J4':(30,55,0),'J5':(55,55,0),'J6':(77.5,55,0),
'U3':(39.75,89.5,180),'F3':(87,104.5,180),'J7':(94,90,90)}
path=sys.argv[2]; SEED=int(sys.argv[3])
if os.path.exists(path):os.remove(path)
b=pcbnew.NewBoard(path)
t=ET.parse(H+'/net.xml'); nets={}
root=t.getroot()
pinnet={}
comps={c.get('ref'):c for c in root.iter('comp') if c.get('ref') in PL}
assert set(comps)==set(PL),set(PL)^set(comps)
for n in root.iter('net'):
    ps=[(x.get('ref'),x.get('pin')) for x in n if x.get('ref') in PL]
    if ps:
        ni=pcbnew.NETINFO_ITEM(b,n.get('name'));b.Add(ni);nets[n.get('name')]=ni
        for p in ps:pinnet[p]=ni
for r,(x,y,a) in PL.items():
    c=comps[r]; l,n=c.findtext('footprint').split(':')
    f=pcbnew.FootprintLoad((H if l=='porch_light' else FP)+'/'+l+'.pretty',n)
    f.SetFPID(pcbnew.LIB_ID(l,n)); f.SetReference(r); f.SetValue(c.findtext('value'))
    f.SetPath(pcbnew.KIID_PATH('/'+c.findall('tstamps')[0].text.split()[0]))
    for fld in f.GetFields():
        if fld.GetName()=='Datasheet':fld.SetText(c.findtext('datasheet') or '')
        if fld.GetName()=='Description':fld.SetText(c.findtext('description') or '')
    b.Add(f); f.SetPosition(V(x,y)); f.SetOrientationDegrees(a)
    for p in f.Pads():
        if r=='U1' and p.GetNumber()=='22':p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        if r in('U2','C2'):p.SetLocalThermalSpokeWidthOverride(mm(.4))
        if (r,p.GetNumber()) in pinnet:p.SetNet(pinnet[(r,p.GetNumber())])
for i,(x,y) in enumerate(((4.5,4.5),(95.5,4.5),(4.5,55.5),(95.5,55.5),(4.5,113.5),(95.5,113.5))):
    f=pcbnew.FootprintLoad(FP+'/MountingHole.pretty','MountingHole_3.2mm_M3'); f.SetFPID(pcbnew.LIB_ID('MountingHole','MountingHole_3.2mm_M3'))
    f.SetReference('H%d'%(i+1)); f.Reference().SetVisible(False)
    f.SetAttributes(f.GetAttributes()|pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    b.Add(f); f.SetPosition(V(x,y))
s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_RECT);s.SetStart(V(0,0));s.SetEnd(V(W,HH));s.SetLayer(pcbnew.Edge_Cuts);s.SetWidth(mm(.1));b.Add(s)
FC,BC=pcbnew.F_Cu,pcbnew.B_Cu
# --- sbroglio su griglia
g=.25; NX,NY=int(W/g)+1,int(HH/g)+1; CL=.25
pads=[]
for f in b.GetFootprints():
    for p in f.Pads():
        bb=p.GetBoundingBox(); q=lambda v,o:v/1e6-o
        hole=p.GetDrillSize().x>0
        pads.append(dict(ref=f.GetReference(),n=p.GetNumber(),net=p.GetNetname(),x=q(p.GetPosition().x,OX),y=q(p.GetPosition().y,OY),
         r=(q(bb.GetLeft(),OX),q(bb.GetTop(),OY),q(bb.GetRight(),OX),q(bb.GetBottom(),OY)),lay=(0,1) if hole else (0,),npth=p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH))
segs=[];vias=[] # (net,layer,x1,y1,x2,y2,w)  (net,x,y)
YY,XX=np.mgrid[0:NY,0:NX]*g
def track(net,l,x1,y1,x2,y2,w):
    if (x1,y1)==(x2,y2):return
    segs.append((net,l,x1,y1,x2,y2,w))
    k=pcbnew.PCB_TRACK(b);k.SetStart(V(x1,y1));k.SetEnd(V(x2,y2));k.SetWidth(mm(w));k.SetLayer((FC,BC)[l]);k.SetNet(nets[net]);b.Add(k)
def via(net,x,y,d=.8,h=.4):
    vias.append((net,x,y));k=pcbnew.PCB_VIA(b);k.SetPosition(V(x,y));k.SetWidth(mm(d));k.SetDrill(mm(h));k.SetNet(nets[net]);b.Add(k)
@functools.lru_cache(None)
def dist_rect(r):return np.hypot(np.maximum(np.maximum(r[0]-XX,XX-r[2]),0),np.maximum(np.maximum(r[1]-YY,YY-r[3]),0))
@functools.lru_cache(None)
def dist_seg(a):
    x1,y1,x2,y2=a;dx,dy=x2-x1,y2-y1;L=dx*dx+dy*dy
    u=np.clip(((XX-x1)*dx+(YY-y1)*dy)/L,0,1);return np.hypot(XX-x1-u*dx,YY-y1-u*dy)
def blocked(net,half):
    B=np.zeros((2,NY,NX),bool); e=.5+half
    B[:]=(XX<e)|(YY<e)|(XX>W-e)|(YY>HH-e)
    B[0]|=(XX>75.2-6.7-half)&(XX<75.2+6.7+half)&(YY<11.75+9.4+half)   # zona sotto il modulo
    for p in pads:
        if p['net']!=net or p['npth']:
            m=dist_rect(p['r'])<CL+half
            for l in p['lay']:B[l]|=m
    for n,l,*a,w in segs:
        if n!=net:B[l]|=dist_seg(tuple(a))<CL+half+w/2
    for n,x,y in vias:
        if n!=net:
            m=np.hypot(XX-x,YY-y)<CL+half+.4;B[0]|=m;B[1]|=m
    return B
DIR=[(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)]
def route(net,w,only=None):
    # A*: lo stato include la direzione; ogni passo devia al massimo di 45 gradi, anche attraverso le vie
    ps=[p for p in pads if p['net']==net and (only is None or (p['ref'],p['n']) in only)]
    T=blocked(net,w/2)|(YY>60); Vb=blocked(net,.4);Vb=Vb[0]|Vb[1]
    for p in pads:Vb|=dist_rect(p['r'])<.45
    def cell(p):
        x=p['x'] if p['ref']!='U1' else 75.2+math.copysign(9.2,p['x']-75.2)
        return (0,round(p['y']/g),round(x/g))
    inside=lambda p:dist_rect(p['r'])<=0
    tree={cell(ps[0])}; own=inside(ps[0]); todo=ps[1:]
    while todo:
        goal={cell(p):p for p in todo}; ok=own.copy()
        for p in todo:ok|=inside(p)
        h=lambda j,i:min(max(abs(j-a),abs(i-d))+.41*min(abs(j-a),abs(i-d)) for _,a,d in goal)
        D={};pr={};pq=[]
        for c in tree:
            for d in range(8):D[(c,d)]=0;heapq.heappush(pq,(h(c[1],c[2]),(c,d)))
        done=set();end=None
        while pq:
            _,st=heapq.heappop(pq)
            if st in done:continue
            done.add(st);(l,j,i),d=st
            if (l,j,i) in goal:end=st;break
            for t in(0,1,-1):
                nd=(d+t)%8;dj,di=DIR[nd];n=(l,j+dj,i+di)
                if not(0<=n[1]<NY and 0<=n[2]<NX) or (T[n] and not(l==0 and ok[n[1],n[2]])):continue
                nc=D[st]+math.hypot(dj,di)*(1 if l==0 else 1.4)+(.6 if t else 0);k=(n,nd)
                if nc<D.get(k,1e9):D[k]=nc;pr[k]=st;heapq.heappush(pq,(nc+h(n[1],n[2]),k))
            k=((1-l,j,i),d)
            if not Vb[j,i] and not T[k[0]] and D[st]+12<D.get(k,1e9):D[k]=D[st]+12;pr[k]=st;heapq.heappush(pq,(D[k]+h(j,i),k))
        if end is None:return False
        P=[end]
        while P[-1] in pr:P.append(pr[P[-1]])
        P=[c for c,_ in reversed(P)];pos=lambda c:(c[2]*g,c[1]*g);i=0
        while i<len(P)-1:
            if P[i][0]!=P[i+1][0]:via(net,*pos(P[i]));i+=1;continue
            d=(P[i+1][1]-P[i][1],P[i+1][2]-P[i][2]);k=i+1
            while k<len(P)-1 and P[k+1][0]==P[k][0] and (P[k+1][1]-P[k][1],P[k+1][2]-P[k][2])==d:k+=1
            track(net,P[i][0],*pos(P[i]),*pos(P[k]),w);i=k
        p=goal[P[-1]];tree.add(P[-1]);own=own|inside(p);todo.remove(p)
    return True
# potenza a mano
def poly(n,w,*p):
    for a,c in zip(p,p[1:]):track(n,0,*a,*c,w)
poly('/+5V_SX',2,(29.5,18),(29.5,8))
poly('/+5V_DX',2,(31,32),(34,32),(46,20),(46,8))
# rete 230 V: solo F.Cu, 2 mm
poly('/230V_L',2,(94,90),(94,92.42),(87,99.42),(87,104.5))
poly('/230V_LF',2,(79.38,99.42),(79.38,104.5),(76.88,107),(73,107),(70.5,104.5))
poly('/230V_N',2,(94,80),(83,91),(78.5,91),(70.5,99))
# reed: smussi a 45 gradi a ogni cambio di direzione
GP=['SX1','SX3','DX1','DX2','DX4','SX2A','SX2B','DX3A','DX3B']
TX=dict(zip(('SX1','SX2A','SX2B','SX3','DX1','DX2','DX3A','DX3B','DX4'),(21.25,26.25,31.25,36.25,51.25,56.25,71.25,76.25,81.25)))
for k,qn in enumerate(TX):
    n='/REED_'+qn; i=GP.index(qn); py=round(1.59+2.54*i,2); cx=round(92.5-.8*i,2); L=round(48.2-1.4*k,2); tx=TX[qn]; c=.5
    for l,*a in((0,83.8,py,cx-1,py),(0,cx-1,py,cx,py+1),(0,cx,py+1,cx,L-c),(1,cx,L-c,cx-c,L),(1,cx-c,L,tx+c,L),(1,tx+c,L,tx,L+c),(0,tx,L+c,tx,56.5)):track(n,l,*a,.3)
    via(n,cx,L-c);via(n,tx,L+c)
ok={}
JP=[n for n in nets if n.startswith('Net-(JP3')][0]
ok[JP]=route(JP,.8)
for n in ['/DATA_3V3_DX','/DATA_3V3_SX']+[n for n in nets if n.startswith('Net-(R')]+['/DATA_DX','/DATA_SX']:ok[n]=route(n,.3)
ok['5V']=route('+5V',.8,only={('U2','14'),('C2','1'),('JP3','1'),('F1','1')})
print('sec',round(time.time()-T0),'non riuscite:',[k for k,v in ok.items() if not v],'via:',len(vias))
# --- zone
def zone(net,lays,pts,prio,sp,solid=False):
    z=pcbnew.ZONE(b);ls=pcbnew.LSET()
    for l in lays:ls.AddLayer(l)
    z.SetLayerSet(ls);o=z.Outline();o.NewOutline()
    for x,y in pts:o.Append(V(x,y))
    z.SetNet(nets[net]);z.SetAssignedPriority(prio);z.SetLocalClearance(mm(.3));z.SetMinThickness(mm(.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(.4));z.SetThermalReliefSpokeWidth(mm(sp));z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS);b.Add(z);return z
R=lambda a,c,d,e:[(a,c),(d,c),(d,e),(a,e)]
# GND e 5 V restano lontani dalla rete, che sta a destra di x=69 e sotto y=78
zone('GND',(FC,BC),[(.5,.5),(W-.5,.5),(W-.5,59.5),(48,59.5),(45,62.5),(45,HH-.5),(.5,HH-.5)],0,1.2)
zone('+5V',(FC,),[(9.3,14),(16.9,14),(16.9,62),(20,65.1),(20,95),(17,98),(6.5,98),(6.5,65.1),(9.3,62.3)],2,2,True)
# via di cucitura GND
free=blocked('GND',.4+.1);free=free[0]|free[1]
for q_ in pads:free|=dist_rect(q_['r'])<.65
free|=(XX>65)&(XX<85.4)&(YY<24)
free|=(XX>8.8)&(XX<17.4)&(YY>13)&(YY<66)
free|=(XX>5.8)&(XX<20.7)&(YY>62)&(YY<98.7)
free|=(XX>43)&(YY>57.5)
for q_ in pads:   # vie accanto a ogni piazzola GND
    if q_['net']!='GND':continue
    want=4 if q_['ref'] in('U3','C1') else 3 if q_['ref'] in('J2','J3') else 1
    d=dist_rect(q_['r'])
    for _ in range(want):
        for q2 in vias:free|=np.hypot(XX-q2[1],YY-q2[2])<1.2
        dd=np.where(free,99,d);j,i=np.unravel_index(dd.argmin(),dd.shape)
        if dd[j,i]<4:via('GND',float(i*g),float(j*g))
for q2 in vias:free|=np.hypot(XX-q2[1],YY-q2[2])<2
for y in np.arange(9,HH-2,7):
    for x in np.arange(3,99,8):
        j,i=int(y/g),int(x/g)
        if not free[j,i]:via('GND',i*g,j*g)
# --- serigrafia
def text(s,x,y,sz=1,lay=pcbnew.F_SilkS,a=0):
    k=pcbnew.PCB_TEXT(b);k.SetText(s);k.SetPosition(V(x,y));k.SetTextSize(pcbnew.VECTOR2I(mm(sz),mm(sz)));k.SetTextThickness(mm(sz*.15));k.SetLayer(lay);k.SetTextAngleDegrees(a)
    if lay==pcbnew.B_SilkS:k.SetMirrored(True)
    b.Add(k)
for f in b.GetFootprints():
    r=f.GetReference();f.Value().SetVisible(False);f.Value().SetLayer(pcbnew.F_Fab)
    f.Reference().SetTextSize(pcbnew.VECTOR2I(mm(1),mm(1)));f.Reference().SetTextThickness(mm(.15))
def ref(r,x,y):b.FindFootprintByReference(r).Reference().SetPosition(V(x,y));b.FindFootprintByReference(r).Reference().SetTextAngleDegrees(0)
for n_,x in TX.items():text(n_,x+1.25,49.9,1)
for r_,x in(('J4',43.2),('J5',63.2),('J6',88.2)):ref(r_,x+1.6,55)
text('REED: segnale a sinistra, GND a destra',40,39.3,1)
for r_,x,ls in(('J2',32,('5V','D','G')),('J3',48.5,('5V','D','G'))):
    for k,t_ in enumerate(ls):text(t_,x+2.5*(k-(len(ls)-1)/2),10.9,1)
ref('J2',26.4,10.9);text('STRIP SX',32.6,12.6);ref('J3',42.8,10.9);text('STRIP DX',49.6,12.6)
ref('F1',22,17.5);text('T2A SX',22,21.5);ref('F2',22,30);text('T2A DX',22,34)
ref('C1',25,41);text('1000uF',26.8,42.6);ref('R1',50.5,16.8);ref('R2',50.5,24.5);ref('U2',57,20);ref('C2',64,13.2)
ref('JP3',60,1.2);text('5V MCU',60,9,.9);ref('U1',75.2,8)
text('PORCH_LIGHT 230V  rev 3',52,34,1.8);text('USB: solo con spina staccata e JP3 tolto',56,37,1)
ref('U3',39.75,87);text('IRM-30-5',39.75,90,1.8)
ref('J7',95,75.6);text('L',86.6,90,1.5);text('N',86.6,76.5,1.5);text('230 V~',86,72.5,1.8);text('PERICOLO',86,69.5,1.8)
ref('F3',83.2,110);text('T1A H 250V',83.2,111.8)
text('PERICOLO 230 V~',82,87,1.8,pcbnew.B_SilkS)
for a_ in((60,66,99,66),(60,66,60,117)):   # confine della zona a 230 V, sui due lati
    for l_ in(pcbnew.F_SilkS,pcbnew.B_SilkS):
        if a_[0]==a_[2] and l_==pcbnew.F_SilkS:continue   # coperto dal modulo
        s=pcbnew.PCB_SHAPE(b,pcbnew.SHAPE_T_SEGMENT);s.SetStart(V(*a_[:2]));s.SetEnd(V(*a_[2:]));s.SetLayer(l_);s.SetWidth(mm(.4));b.Add(s)
b.GetTitleBlock().SetTitle('PORCH_LIGHT 230V - Illuminazione Kallax');b.GetTitleBlock().SetRevision('3');b.GetTitleBlock().SetDate('2026-12-28')
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(path,b)
