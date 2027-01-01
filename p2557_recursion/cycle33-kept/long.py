import sys,subprocess,time; sys.argv=['x',sys.argv[1]]
from pairs import prog
N=sys.argv[1]
# good: the shifted chain ends in another value; the asked pair (p,q) is never written otherwise / written back
def other(k,bad):
    n=k+1; v=['p']*(n-1)+['q']
    pre=''.join(f'let x{i} = {a}; ' for i,a in enumerate(v))
    st=''.join(f'let t{i} = x{min(i+1,n-1)}; loan_write(x{i}) {{ |w| store(w, t{i}) }}; ' for i in range(n))
    keep='let t = l; loan_write(l) { |w| store(w, t) };' if not bad else 'let t = x0; loan_write(l) { |w| store(w, t) };'
    return f'''fn main() -> unit {{ unit }}
export(c) fn go(p: u8, q: u8, r: u8) -> usize {{ if (p <= r) {{ unit }} else {{ return usize(0); }};
let l = p; let h = r; {pre} loop (i = usize(0)) {{ if (i >= usize(9)) {{ break usize(0); }} else {{ unit }}; let d = h - l; {keep} {st} continue(i + usize(1)); }} }}
'''
for k in (1,4,7,8,9,16,24,28,30,31,32,33,40,60):
    row=[k]
    for bad in (0,1):
        for f in (other,lambda k,b:prog(k,b,'flat','place','param','u8')):
            open('/tmp/sp/l.nl','w').write(f(k,bad)); t=time.time(); r=subprocess.run([N,'--check','/tmp/sp/l.nl'],capture_output=True,text=True)
            row.append(('ok' if not r.returncode else r.stderr.split('[')[1].split(']')[0][:12])+f' {time.time()-t:.2f}')
    print(*row,sep=' | ')
