# controllo indipendente: angolo tra ogni coppia di piste della stessa rete che si toccano (anche a meta' o tramite via)
import pcbnew,sys,math
b=pcbnew.LoadBoard(sys.argv[1]);T=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_TRACE_T];VI=[t for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T]
E=lambda t:[(t.GetStart().x,t.GetStart().y),(t.GetEnd().x,t.GetEnd().y)]
def on(p,t):
    a,c=E(t);L=math.dist(a,c);return abs((c[0]-a[0])*(p[1]-a[1])-(c[1]-a[1])*(p[0]-a[0]))/L<2000 and min(a[0],c[0])-2000<=p[0]<=max(a[0],c[0])+2000 and min(a[1],c[1])-2000<=p[1]<=max(a[1],c[1])+2000
bad=[];n=0;od=[]
for t in T:
    a,c=E(t);g=math.degrees(math.atan2(c[1]-a[1],c[0]-a[0]))%45
    if min(g,45-g)>.1:od.append((t.GetNetname(),g))
for i,t in enumerate(T):
    for u in T[i+1:]:
        if t.GetNetCode()!=u.GetNetCode():continue
        for p in set(E(t)+E(u)):
            if not(on(p,t) and on(p,u)):continue
            if t.GetLayer()!=u.GetLayer() and not any(math.dist(p,(v.GetPosition().x,v.GetPosition().y))<2000 for v in VI):continue
            A=[[math.atan2(q[1]-p[1],q[0]-p[0]) for q in E(s) if math.dist(p,q)>2000] for s in(t,u)]
            for x in A[0]:
                for y in A[1]:
                    d=abs(math.degrees(x-y))%360;d=min(d,360-d);n+=1
                    if d<134.9:bad.append((t.GetNetname(),round(p[0]/1e6-50,2),round(p[1]/1e6-50,2),round(d)))
print('angoli controllati:',n,'| sotto 135 gradi:',bad,'| segmenti non a multipli di 45:',od)
