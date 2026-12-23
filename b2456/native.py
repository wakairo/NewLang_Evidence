import subprocess,sys,os,itertools
from concurrent.futures import ThreadPoolExecutor
os.chdir('/tmp/s/nq'); NL=os.environ.get('NLC','/tmp/b1/newlangc')
W=['-std=c17','-pedantic','-Wall','-Wextra','-Werror','-fstrict-aliasing','-Wstrict-aliasing=2','-Wno-unused-label']
CC={'gcc':['gcc-14'],'clang':['clang']}
TRAP=['-fsanitize=undefined','-fsanitize-trap=all']
MODE={'O0':['-O0'],'O2':['-O2','-fno-builtin-malloc','-fno-builtin-free'],'O2b':['-O2'],'O3b':['-O3'],'san0':['-O0','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all'],'san2':['-O2','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all']}
def job(a):
    f,r,cc,m=a; c=f'n/{f}.{r}.c'; x=f'n/{f}.{r}.{cc}.{m}'
    MM=dict(MODE,san0=['-O0',*TRAP],san2=['-O2','-fno-builtin-malloc',*TRAP]) if cc=='clang' else MODE
    q=subprocess.run([*CC[cc],*W,*(['-Wuse-after-free=3'] if cc=='gcc' else []),*MM[m],'-c',c,'-o',x+'.o'],capture_output=True,text=True)
    if q.returncode: return f,r,cc,m,'CC '+q.stderr.strip().splitlines()[1][:220],[]
    q=subprocess.run([CC[cc][0],*[z for z in MM[m] if 'sanit' in z],x+'.o','wrap.o','-Wl,--wrap=malloc,--wrap=free','-o',x],capture_output=True,text=True)
    if q.returncode: return f,r,cc,m,'LD '+q.stderr[-300:],[]
    out=[]
    def run(env):
        e=dict(os.environ,LEDGER=x+'.l',**env); p=subprocess.run(['./'+x],env=e,capture_output=True,text=True); return p.returncode,open(x+'.l').read().strip() if p.returncode==0 else p.stderr[:300]
    out.append(('ok',)+run({})); N=int(out[0][2].split()[0][4:]) if out[0][1]==0 else 0
    for n in range(N):
        out.append((f'only{n}',)+run({'FAIL_AT':str(n)})); out.append((f'from{n}',)+run({'FAIL_AT':str(n),'FAIL_STICKY':'1'}))
    bad=[o for o in out if o[1] or 'live=0' not in o[2]]
    return f,r,cc,m,'PASS %d runs'%len(out) if not bad else 'FAIL '+repr(bad[:2]),out
if __name__=='__main__':
    subprocess.run(['gcc','-O1','-c','wrap.c','-o','wrap.o'],check=True)
    reprs=os.environ.get('R','u p').split(); jobs=[]
    for f in sys.argv[1:]:
        for r in reprs:
            q=subprocess.run([NL,f+'.nl'],env=dict(os.environ,NL_PROTO_REPR=r),capture_output=True,text=True)
            if q.returncode: print(f,r,'EMIT',q.stderr.splitlines()[0]); continue
            open(f'n/{f}.{r}.c','w').write(q.stdout); jobs+=[(f,r,c,m) for c in CC for m in MODE]
    with ThreadPoolExecutor(4) as ex: res=list(ex.map(job,jobs))
    seen={}
    for f,r,cc,m,v,o in res: seen.setdefault((f,r,v),[]).append(cc+'-'+m); 
    for (f,r,v),l in seen.items(): print(f,r,v,' '.join(l) if len(l)<12 else 'all12')
    led={}
    for f,r,cc,m,v,o in res:
        for k in o: led.setdefault((f,k[0]),set()).add(k[1:])
    for k,v in sorted(led.items()): os.environ.get('LED') and print(' ledger',*k,v)
