"""sumbits.py COMPILER [N]: the same fault at every one of N kinds (64), so that no place in a set of kinds is lost (#2567).
drop/twice: the arm of kind i, for every i. same: a match on e inside arm j of a match on e; arm i of the inner one indexes without a test: broken if i = j,
and never run if i is not j. after: e is replaced by kind j first, then the same. Prints what is accepted; a broken one that is accepted is FALSE."""
import sys,subprocess,tempfile,pathlib,collections
from concurrent.futures import ThreadPoolExecutor
c=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 64; D='sum E { '+' '.join(f'K{i},' for i in range(n))+' }\n'; H='fn f(e: E, s: span<read,u8>) -> u8 {\n'
arms=lambda skip=None,two=None,at=None,body='u8(0)',to=None: ''.join((f' K{i} => {{ {body if i==at else "u8(%d)"%(i%250)} }},\n')*(2 if i==two else 1) for i in range(n) if i!=skip); bad='read(element(s, usize(0)))'
P=[('good',0,0,False,H+'match e {\n'+arms()+'} }')]+[('drop',i,i,True,H+'match e {\n'+arms(skip=i)+'} }') for i in range(n)]+[('twice',i,i,True,H+'match e {\n'+arms(two=i)+'} }') for i in range(n)]
W=sorted({0,1,n//4-1,n//4,n//2-1,n//2,n//2+1,3*n//4,n-2,n-1}|{15,16,31,32}&set(range(n)))
P+=[('same',i,j,i==j,H+'match e {\n'+arms(at=j,body='match e {\n'+arms(at=i,body=bad)+'}')+'} }') for i in W for j in W]+[('after',i,j,i==j,H+f'let g = E::K{j};\nmatch g {{\n'+arms(at=i,body=bad)+'} }') for i in W for j in W]
def ck(p):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(D+p[4]+'\nexport(c) fn go(nonnull s: span<read,u8>) -> u8 { f(E::K0, s) }\n'); f.flush(); q=subprocess.run([c,'--check',f.name],capture_output=True,text=True); return q.returncode,q.stderr.split('[')[-1].split(']')[0] if q.returncode else 'ok'
with ThreadPoolExecutor(4) as x: R=list(zip(P,x.map(ck,P)))
for k in('good','drop','twice','same','after'): print(k,dict(collections.Counter(('broken ' if p[3] else 'sound ')+r[1] for p,r in R if p[0]==k)))
print('FALSE',[p[:3] for p,r in R if p[3] and r[0]==0])
