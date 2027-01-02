"""own36_words.py COMPILER OWN36.py: the 712 programs of Track F with the body of each helper function cut down to what its words tell:
a condition is not known, and a number that is written or handed back is not known. What is ended, kept or made stays (#2596, cycle 36)."""
import sys,re,os,io,contextlib,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from words import funcs
V=os.path.abspath(sys.argv[1]); src=open(sys.argv[2]).read(); G={'__name__':'x'}; sys.argv=['own36.py']
try:
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,'own36','exec'),G)
except (SystemExit,IndexError): pass
L=G['L']
W='''
fn w_coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, } }
fn w_u8(v: u8) -> u8 { if (w_coin()) { v } else { if (w_coin()) { u8(0) } else { u8(255) } } }
'''
def cut(s):
    n=0
    for name,a,r,b,j in reversed(funcs(s)):
        if name in('main','go'): continue
        t=re.sub(r'\bif \(c\)','if (w_coin())',s[b:j]); t=re.sub(r'\b(?<!w_)u8\((\d+)\)',r'w_u8(u8(\1))',t)
        n+=t!=s[b:j]; s=s[:b]+t+s[j:]
    return s+W,n
def run(x):
    i,s=x; f=f'/tmp/ow/{i}.nl'; open(f,'w').write(s); p=subprocess.run([V,'--check',f],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); return p.returncode,m and m[1]
os.makedirs('/tmp/ow',exist_ok=True)
A=[l[4] for l in L]; B=[cut(s) for s in A]
with ThreadPoolExecutor(8) as e: X=[*e.map(run,enumerate(A))]; Y=[*e.map(run,enumerate(b[0] for b in B))]
print('programs',len(L),'bodies cut',sum(b[1]>0 for b in B),collections.Counter((('right' if l[3] else 'wrong'),'as written '+str(x[0]),'by words '+str(y[0])) for l,x,y in zip(L,X,Y)))
for l,x,y in zip(L,X,Y):
    if (not l[3] and y[0]==0) or (x[0]==0)!=(y[0]==0): print('right' if l[3] else 'WRONG',*l[:3],x,y)
