# controllo indipendente dal DRC: distanze del rame a 230 V, in pianta (lati sommati, quindi per eccesso di prudenza)
import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]);MIN=8.0;MIN_LN=2.5;MIN_BORDO=4.0;TESTA=3.0
R={}
def add(net,ps):R.setdefault(net,pcbnew.SHAPE_POLY_SET()).Append(ps)
def poli(o,l,extra=0):
    p=pcbnew.SHAPE_POLY_SET();o.TransformShapeToPolygon(p,l,extra,5000,pcbnew.ERROR_OUTSIDE);return p
for l in(pcbnew.F_Cu,pcbnew.B_Cu):
    for t in b.GetTracks():
        if t.IsOnLayer(l):add(t.GetNetname(),poli(t,l))
    for p in b.GetPads():
        if p.IsOnLayer(l) and p.GetAttribute()!=pcbnew.PAD_ATTRIB_NPTH:add(p.GetNetname() or 'senza rete',poli(p,l))
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.IsOnLayer(l):add(z.GetNetname(),z.GetFilledPolysList(l))
for p in R.values():p.Simplify()
def seg(ps):
    out=[]
    for i in range(ps.OutlineCount()):
        for c in [ps.Outline(i)]+[ps.Hole(i,h) for h in range(ps.HoleCount(i))]:out+=[c.CSegment(k) for k in range(c.SegmentCount())]
    return out
def dist(a,c):
    B=seg(c);return min(s.Distance(t) for s in seg(a) for t in B)/1e6
rete=[n for n in R if n.startswith('/230V')];ok=len(rete)==3;print('reti a 230 V:',sorted(rete))
import itertools
bassa=pcbnew.SHAPE_POLY_SET()
for n in R:
    if n not in rete:bassa.Append(R[n])
for n in rete:
    d=dist(R[n],bassa);e=R[n].BBox();q=b.GetBoardEdgesBoundingBox()
    bordo=min(e.GetLeft()-q.GetLeft(),e.GetTop()-q.GetTop(),q.GetRight()-e.GetRight(),q.GetBottom()-e.GetBottom())/1e6
    viti=min(min(s.Distance(p.GetPosition()) for s in seg(R[n]))/1e6-TESTA for p in b.GetPads() if p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH and p.GetDrillSize().x>3e6)
    print(f'{n}: bassa tensione {d:.2f} mm, bordo {bordo:.2f} mm, testa viti M3 {viti:.2f} mm');ok&=d>=MIN and bordo>=MIN_BORDO and viti>=MIN
for x,y in itertools.combinations(rete,2):
    d=dist(R[x],R[y]);print(f'{x} - {y}: {d:.2f} mm');ok&=d>=MIN_LN
print('distanze 230 V:','OK' if ok else 'NON RISPETTATE');sys.exit(not ok)
