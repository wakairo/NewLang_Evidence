import given_axes as g,run,itertools,collections
H=g.H;T=g.g.TAIL
A={'G':'Box::Gone(u8(3))','G2':'Box::Gone(u8(2))','L':'Box::Lost','Gv':'Box::Gone(x)'}
U={'call':'bclose(j)','match':'match j { Gone(v) => { v }, Kept(z) => { shut(z) }, Lost => { u8(0) }, }','two':'match j { Gone(v) => { v }, Lost => { u8(0) }, }','swap':'match j { Lost => { u8(0) }, Gone(v) => { v }, Kept(z) => { shut(z) }, }'}
c=collections.defaultdict(list)
for (a,ta),(b,tb),(u,tu),w in itertools.product(A.items(),A.items(),U.items(),('','if','let','const','fn','nest')):
    i='if (d) { %s } else { %s }'%(ta,tb); h=''
    if w=='if': i='if (c) { %s } else { %s }'%(ta,i)
    if w=='let': i='{ let q = %s; q }'%i
    if w=='const': i=i.replace('(d)','(true)')
    if w=='fn': h='fn mk(d: bool, x: u8) -> Box { '+i+' }\n'; i='mk(d, x)'
    if w=='nest': tu='if (c) { let o = %s; o } else { %s }'%(tu,tu)
    t=H+h+'export(c) fn go(c: bool, d: bool) -> u8 { let x = if (c) { u8(1) } else { u8(2) }; let j = '+i+'; '+tu+' }\n'+T
    R=[run.run(f'{k}',t) for k in __import__("sys").argv[1:]]
    s=''.join('o' if r[0]==0 and r[1]==0 else 'X' if (r[0]==0)!=(r[1]==0) else '-' for r in R); c[s,R[1][2]].append((a,b,u,w))
for k,v in c.items(): print(k,len(v),v[:9])
