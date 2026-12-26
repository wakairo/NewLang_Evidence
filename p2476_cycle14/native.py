"""Run the converted programs (every old entry stopped) against the C of the old route: exit code, allocations and frees in order, with each allocation failing in turn, under ASan/UBSan.  usage: native.py TREE COMPILER DIR"""
import subprocess,os,sys,re,collections,tempfile
from concurrent.futures import ThreadPoolExecutor as E
T,B,D=sys.argv[1:];W=tempfile.mkdtemp()
subprocess.run(['gcc-14','-c','-fno-builtin',T+'/tests/p2507/trace.c','-o',W+'/t.o'],check=True)
def go(src,n,sup):
    p=subprocess.run([B,src],capture_output=True,text=True,env=dict(os.environ,NLSUP=sup))
    if p.returncode:return 'refused'
    open(n+'.c','w').write(p.stdout)
    subprocess.run(['gcc-14','-std=c17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-builtin',n+'.c',W+'/t.o','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',n],check=True)
    o=[]
    for f in range(6):
        q=subprocess.run([n],capture_output=True,text=True,env=dict(os.environ,P2507_FAIL=str(f)));o.append((q.returncode,q.stdout,q.stderr[:300]))
    os.remove(n);return o
def one(a):
    i,l=a;f,_,x,y=l.rstrip('\n').split('\t')
    if x!='ok':return None
    n=f'{W}/{i}';t=open(D+'/'+f.replace('/','__')).read();k='rewrite'
    if y!='ok':t=re.sub(r'let (\w+)\s*=\s*loan_write\(\s*(\w+@\w+)\s*\)',r'let \1 = \2; loan_write(\2)',t);k='rewrite+read first'
    open(n+'.nl','w').write(t)
    a,b=go(T+'/'+f,n+'a','0'),go(n+'.nl',n+'b','30')
    return k,f,'same' if a==b else 'DIFF',a[0],any(r[2] for r in b),b[0]
with E(2) as e:R=[r for r in e.map(one,enumerate(open('conv.tsv'))) if r]
print(collections.Counter((r[0],r[2],'report' if r[4] else 'clean') for r in R))
print('allocations seen',collections.Counter(r[5][1].count('A') for r in R))
for r in R:
    if r[2]!='same' or r[4]:print(r)
