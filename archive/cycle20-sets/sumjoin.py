"""sumjoin.py COMPILER [N]: which kinds can come, and with which value, for every pair i, j of N kinds (64) (#2567).
good: e is kind j with 7, or kind i with a value x from C; arm j adds 1 without a test, arm i tests first. Three bad ones, which overflow for the largest x:
 swap   arm i adds without a test, arm j tests          big    kind j comes with 7 or with x, and kind i with 7; arm j adds without a test
 only   kind j comes with 7 or with x, nothing else; arm j adds without a test
Three ways to e: if, a value that a loop carries, a function that returns it. A checker that takes one kind for another accepts a bad one."""
import sys,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
c=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 64; D='sum E { '+' '.join(f'K{i}(usize),' for i in range(n))+' }\n'
def text(way,i,j,f):
    add=i if f=='swap' else j; test=j if f=='swap' else i
    arms='\n'.join(f'        K{k}(v) => {{ '+('v + usize(1)' if k==add else 'if (v < usize(1000)) { v + usize(1) } else { usize(0) }' if k==test else f'usize({k})')+' },' for k in range(n))
    V=[f'E::K{j}(usize(7))']+{'good':[f'E::K{i}(x)'],'swap':[f'E::K{i}(x)'],'big':[f'E::K{i}(usize(7))',f'E::K{j}(x)'],'only':[f'E::K{j}(x)']}[f]
    ch=V[-1]
    for k in reversed(range(len(V)-1)): ch=f'if (w == usize({k})) {{ {V[k]} }} else {{ {ch} }}'
    pre,e={'if':('',ch),'loop':('',f'loop (e = {V[0]}, w = k) {{ if (w > usize(3)) {{ break e; }} else {{ unit }}; continue({ch}, w + usize(1)); }}'),'call':(f'fn make(w: usize, x: usize) -> E {{ {ch} }}\n','make(k, x)')}[way]
    return D+pre+f'export(c) fn go(k: usize, x: usize) -> usize {{\n'+('    let w = k;\n' if way=='if' else '')+f'    let e = {e};\n    match e {{\n{arms}\n    }}\n}}\n'
def ck(j):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(text(*j)); f.flush(); q=subprocess.run([c,'--check',f.name],capture_output=True,text=True); return 'ok' if q.returncode==0 else q.stderr.split('[')[1].split(']')[0]
W=['if','loop','call']; J=[(w,i,j,b) for i in range(n) for j in range(n) if i!=j for b in('good','swap','big','only') if b!='only' or i==(j+1)%n for w in(W if abs(i-j) in(16,32,48) or (i+j)%7==0 or b=='only' else ['if'])]
if __name__=='__main__':
    with ThreadPoolExecutor(4) as x: R=list(zip(J,x.map(ck,J)))
    for k,v in sorted(collections.Counter((j[3],j[0],r) for j,r in R).items()): print(*k,v)
    print('FALSE',[j for j,r in R if j[3]!='good' and r=='ok'][:10],'GOOD REFUSED',[j for j,r in R if j[3]=='good' and r!='ok'][:5])
