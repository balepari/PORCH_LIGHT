import sys,os,uuid
o=sys.argv[1]+'/porch_light.pretty'; os.makedirs(o,exist_ok=True); k=[0]
def u():k[0]+=1;return '(uuid "%s")'%uuid.uuid5(uuid.NAMESPACE_URL,'plfp/%d'%k[0])
L=lambda a,b,c,d,l,w:f'(fp_line (start {a} {b}) (end {c} {d}) (stroke (width {w}) (type solid)) (layer "{l}") {u()})'
def T(t,x,y,l,s=1,a=0):return f'(fp_text user "{t}" (at {x} {y} {a}) (layer "{l}") {u()} (effects (font (size {s} {s}) (thickness {s*.15:.3f}))))'
def P(k_,v,y,l):return f'(property "{k_}" "{v}" (at 0 {y} 0) (layer "{l}") {u()} (effects (font (size 1 1) (thickness 0.15))))'
s=['(footprint "RP2040-Zero_Castellated" (version 20251028) (generator "porch_light") (layer "F.Cu")',
'(descr "Waveshare RP2040-Zero 18x23.5mm saldato di piatto dai castellati, USB verso -Y") (tags "RP2040 Zero castellated")',
P('Reference','REF**',-3,'F.SilkS'),P('Value','RP2040-Zero_Castellated',3,'F.Fab'),'(attr smd)']
pad=lambda n,x,y,w,h:f'(pad "{n}" smd roundrect (at {x:g} {y:g}) (size {w} {h}) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio 0.15) {u()})'
for i in range(9):s.append(pad(1+i,8.6,round(-10.16+2.54*i,2),3.4,1.6))
for i in range(5):s.append(pad(10+i,round(5.08-2.54*i,2),11.35,1.6,3.4))
for i in range(9):s.append(pad(15+i,-8.6,round(10.16-2.54*i,2),3.4,1.6))
for a in((-9,-11.75,9,-11.75),(9,-11.75,9,11.75),(9,11.75,-9,11.75),(-9,11.75,-9,-11.75),(-4.5,-12.95,4.5,-12.95),(-4.5,-12.95,-4.5,-11.75),(4.5,-12.95,4.5,-11.75)):s.append(L(*a,'F.Fab',.1))
for a in((-9,11.9,-6.3,11.9),(9,11.9,6.3,11.9)):s.append(L(*a,'F.SilkS',.15))
for a in((-10.55,-13.2,10.55,-13.2),(10.55,-13.2,10.55,13.3),(10.55,13.3,-10.55,13.3),(-10.55,13.3,-10.55,-13.2)):s.append(L(*a,'F.CrtYd',.05))
s.append(T('USB',0,-9.5,'F.SilkS'))
s.append(f'(zone (net 0) (net_name "") (layer "F.Cu") {u()} (name "sotto_modulo") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25) (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) (polygon (pts (xy -6.7 -11.7) (xy 6.7 -11.7) (xy 6.7 9.4) (xy -6.7 9.4))))')
s.append(')')
open(o+'/RP2040-Zero_Castellated.kicad_mod','w',newline='\n').write('\n'.join(s)+'\n')
open(sys.argv[1]+'/fp-lib-table','w',newline='\n').write('(fp_lib_table\n  (version 7)\n  (lib (name "porch_light")(type "KiCad")(uri "${KIPRJMOD}/porch_light.pretty")(options "")(descr "Footprint di PORCH_LIGHT"))\n)\n')
