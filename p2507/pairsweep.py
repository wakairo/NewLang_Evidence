# python3 pairsweep.py A B TREE: every .nl as it is (C and diagnostics) and with its last expressions returned (--check)
import subprocess,sys,os,re,tempfile
from concurrent.futures import ThreadPoolExecutor
A,B,T=sys.argv[1:4]; os.chdir(T)
F=[f for f in subprocess.run(['git','ls-files','*.nl'],capture_output=True,text=True).stdout.split() if 'p2507' not in f]
conv=lambda t: re.sub(r'\n(    )(?!return|let|//|match|if|\}|loop)([^\n;]+)\n\}\n', r'\n\1return \2;\n}\n', t)
def r(c,*a,i=None):
    try: q=subprocess.run([c,*a],input=i,capture_output=True,timeout=120); return q.returncode,q.stdout,q.stderr
    except subprocess.TimeoutExpired: return 'T',b'',b''
def one(f):
    x,y=r(A,f),r(B,f); d=[] if x==y else [(f,x[0],y[0],x[1]==y[1],x[2][-160:],y[2][-160:])]
    t=open(f,errors='replace').read(); u=conv(t)
    if u!=t:
        x,y=r(A,'--check','/dev/stdin',i=u.encode()),r(B,'--check','/dev/stdin',i=u.encode())
        if x!=y: d.append(('return',f,x[0],y[0],x[2][-160:],y[2][-160:]))
        d.append(None)
    return d
with ThreadPoolExecutor(3) as e: D=[d for x in e.map(one,F) for d in x]
print(len(F),'returned',D.count(None),'different',[d for d in D if d][:8])
