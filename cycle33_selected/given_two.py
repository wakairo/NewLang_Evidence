"""PR 2669: the arms of a match give a sum without an owner, or an owner and none, that they make themselves."""
import given_axes as g,itertools,sys,run,collections
A={'gone1':'Box::Gone(u8(1))','gone2':'Box::Gone(u8(2))','lost':'Box::Lost','none':'if (d) { Box::Lost } else { Box::Gone(u8(3)) }','made':'match open(u8(3)) { Vacant => { Box::Lost }, Sealed(q) => { Box::Kept(q) }, }','y':'Box::Kept(y)'}
L=[]
for m in('open','open late','bound','known','alloc','option','if in'):
    for a,b in itertools.product(A,A):
        if a=='y' or (b=='y' and m not in('open','bound','if in')): continue
        t=g.M[m]; n=t.count('%s'); t=t.replace('%s',A[a],n-1).replace('%s',A[b])
        if b=='y': t=t.replace(g.Y,'')
        for u in(f'bclose(j)','match j { Gone(v) => { v }, Kept(z) => { shut(z) }, Lost => { u8(0) }, }'):
            L.append(((m,a,b,u[:3]),g.H+'export(c) fn go(c: bool, d: bool) -> u8 { let j = '+t+'; '+u+' }\n'+g.g.TAIL))
c=collections.Counter()
for n,t in L:
    s=''.join('o' if r[0]==0 and r[1]==0 else 'X' if (r[0]==0)!=(r[1]==0) else '-' for r in(run.run(k,t) for k in sys.argv[1:])); c[s]+=1
    if s[-1]=='X' or s[0]=='o'!=s[-1]: print(s,n)
print(c)
