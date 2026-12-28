import re,os,sys
L=os.environ['LOCALAPPDATA']+'/Programs/KiCad/10.0/share/kicad/symbols/'
def parse(t):
    st=[[]]
    for m in re.finditer(r'"((?:\\.|[^"\\])*)"|([()])|([^\s()"]+)',t):
        if m[2]=='(':st.append([])
        elif m[2]==')':x=st.pop();st[-1].append(x)
        elif m[1] is not None:st[-1].append('"'+m[1]+'"')
        else:st[-1].append(m[3])
    return st[0][0]
def lib(n):
    return {s[1].strip('"'):s for s in parse(open(L+n+'.kicad_sym',encoding='utf8').read()) if isinstance(s,list) and s[0]=='symbol'}
if __name__=='__main__':
    for l,ns in [('74xx',['74AHCT125']),('Connector',['Barrel_Jack','Screw_Terminal_01x02']),('Device',['Fuse','R','C','C_Polarized']),('Switch',['SW_Reed']),('Connector_Generic',['Conn_01x03','Conn_01x04']),('power',['+5V','GND','PWR_FLAG'])]:
        d=lib(l)
        for n in ns:
            s=d[n];print('##',n,[x for x in s if x[0]=='extends'],[ (x[1],x[2]) for x in s if x[0]=='property'][:4])
            for u in s:
                if u[0]=='symbol':
                    for p in u:
                        if p[0]=='pin':print(u[1],p[1],[q for q in p if q[0] in('at','length')],[q[1] for q in p if q[0] in('name','number')])
