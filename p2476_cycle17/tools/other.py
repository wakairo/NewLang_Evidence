import subprocess,re,os,sys
from concurrent.futures import ThreadPoolExecutor
A,B='/home/user/w/x_b17/newlangc',sys.argv[1]
F=[f for f in subprocess.run(['git','ls-files','*.nl'],capture_output=True,text=True).stdout.split('\n') if f and not re.search(r'\bLiveTail\b',open(f).read())]
W='''#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
void *__real_malloc(size_t);void __real_free(void*);static int n,k=-1;static struct{void*p;size_t z;int i;}L[64];
void *__wrap_malloc(size_t z){if(k<0){char*e=getenv("K");k=e?atoi(e):0;}n++;if(n==k){printf("N%d:%zu ",n,z);return 0;}void*p=__real_malloc(z);if(n<64){L[n].p=p;L[n].z=z;L[n].i=n;}printf("A%d:%zu ",n,z);return p;}
void __wrap_free(void*p){for(int i=n<63?n:63;i>0;i--)if(L[i].p==p&&p){printf("F%d ",i);L[i].p=0;break;}__real_free(p);}
__attribute__((destructor))static void z(void){for(int i=0;i<64;i++)if(L[i].p)printf("LEAK%d ",i);}
'''
os.makedirs('/tmp/ot',exist_ok=True);open('/tmp/ot/w.c','w').write(W)
subprocess.run(['gcc-14','-w','-c','/tmp/ot/w.c','-o','/tmp/ot/w.o'],check=True)
def cc(c,f,a,n):
    p=subprocess.run([c]+a+[f],capture_output=True,text=True)
    if p.returncode:return p,None
    open(n+'.c','w').write(p.stdout)
    g=subprocess.run(['gcc-14','-std=c17','-w','-O1','-fsanitize=undefined','-fno-builtin',n+'.c','/tmp/ot/w.o','-Wl,--wrap=malloc,--wrap=free','-o',n],capture_output=True,text=True)
    if g.returncode:return p,('NOLINK',g.stderr[-300:])
    r=[]
    for k in range(8):
        q=subprocess.run([n],capture_output=True,text=True,env={'K':str(k)},timeout=20);r.append((q.returncode,q.stdout,q.stderr[:200]))
        if k and f'N{k}:' not in q.stdout:break
    return p,r
def quick(f):
    for a in ([],['--contracts=assume']):
        x,y=[subprocess.run([c]+a+[f],capture_output=True) for c in (A,B)]
        if (x.returncode,x.stdout,x.stderr)!=(y.returncode,y.stdout,y.stderr):return f
def one(x):
    i,f=x;out=[]
    for a in ([],['--contracts=assume']):
        p,ra=cc(A,f,a,f'/tmp/ot/{i}a');q,rb=cc(B,f,a,f'/tmp/ot/{i}b')
        if (p.returncode,p.stdout,p.stderr)!=(q.returncode,q.stdout,q.stderr):out.append((f,'assume' if a else 'normal',p.returncode,q.returncode,'same run' if ra==rb else (ra,rb),q.stderr.strip()[:230],'assert' in re.sub('//.*','',open(f).read())))
    return out
with ThreadPoolExecutor(4) as ex:D=[f for f in ex.map(quick,F) if f]
print(len(D),'files differ')
with ThreadPoolExecutor(4) as ex:R=[y for x in ex.map(one,enumerate(D)) for y in x]
import collections,json;json.dump(R,open('/tmp/other.json','w'))
print(len(F),collections.Counter((r[1],r[2],r[3],r[4] if r[4]=='same run' else 'run differs' if r[3]==0 and r[2]==0 else '-','assert' if r[6] else 'no assert') for r in R))
for r in R:
    if r[2]==0 and r[3]==0 and r[4]!='same run':print(r[:5])
print(collections.Counter(re.sub(r'^\S+ ','',r[5]) for r in R if r[3]).most_common(6))
