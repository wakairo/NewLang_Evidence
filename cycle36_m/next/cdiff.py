"""cdiff.py 古い版 新しい版 DIR… ：判定、診断、出たCを、全部の .nl で比べる。"""
import sys,subprocess,glob
from concurrent.futures import ThreadPoolExecutor
a,b,*d=sys.argv[1:]
F=sorted({f for x in d for f in glob.glob(x+'/**/*.nl',recursive=True)})
def g(v,f):
    try: p=subprocess.run([v,f],capture_output=True,timeout=60); return p.returncode,p.stdout,p.stderr
    except subprocess.TimeoutExpired: return 'T',b'',b''
def t(f): x,y=g(a,f),g(b,f); return f,x[0]==0,x[0]==y[0],x==y
R=list(ThreadPoolExecutor(4).map(t,F))
print(len(R),'受理',sum(r[1] for r in R),'判定差',[r[0] for r in R if not r[2]][:9],'文やCの差',sum(not r[3] for r in R),[r[0] for r in R if not r[3]][:12])
