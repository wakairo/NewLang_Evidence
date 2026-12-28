"""使い方: measure.py COMPILER OUTDIR [SRCROOT] [番号...]  80本を1本ずつ流し、OUTDIR/result.json に書く。"""
import sys,os,subprocess,json,time,pathlib,resource
R=pathlib.Path(__file__).resolve().parent.parent
comp=sys.argv[1]; out=pathlib.Path(sys.argv[2]); src=pathlib.Path(sys.argv[3]) if len(sys.argv)>3 else R
only=set(sys.argv[4:])
out.mkdir(parents=True,exist_ok=True)
LIMIT=120
def run(cmd,env=None,limit=LIMIT):
    t=time.time(); o=open(out/'so','wb'); e=open(out/'se','wb')
    p=subprocess.Popen(cmd,stdout=o,stderr=e,env={**os.environ,**(env or {})})
    to=False
    while True:
        pid,st,ru=os.wait4(p.pid,os.WNOHANG)
        if pid: break
        if time.time()-t>limit: p.kill(); to=True; pid,st,ru=os.wait4(p.pid,0); break
        time.sleep(0.002)
    p.returncode=0
    rc='timeout' if to else (os.waitstatus_to_exitcode(st))
    return dict(rc=rc,s=round(time.time()-t,3),mb=round(ru.ru_maxrss/1024,1),out=(out/'so').read_text(errors='replace')[:3000],err=(out/'se').read_text(errors='replace')[:6000])
cnt=out/'count.so'
if not cnt.exists():
    (out/'count.c').write_text(r'''
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
static long a,f; static void *(*rm)(size_t),*(*rc)(size_t,size_t),*(*ra)(size_t,size_t); static void (*rf)(void*); static int on;
__attribute__((constructor)) static void s(void){rm=dlsym(RTLD_NEXT,"malloc");rc=dlsym(RTLD_NEXT,"calloc");ra=dlsym(RTLD_NEXT,"aligned_alloc");rf=dlsym(RTLD_NEXT,"free");on=1;}
extern void *__libc_malloc(size_t); extern void *__libc_calloc(size_t,size_t); extern void __libc_free(void*);
void *malloc(size_t n){void*p=__libc_malloc(n);if(on&&p)a++;return p;}
void *calloc(size_t n,size_t m){void*p=__libc_calloc(n,m);if(on&&p)a++;return p;}
void *aligned_alloc(size_t n,size_t m){void*p=ra(n,m);if(on&&p)a++;return p;}
void free(void*p){if(on&&p)f++;__libc_free(p);}
__attribute__((destructor)) static void e(void){on=0;const char*n=getenv("COUNT_OUT");FILE*o=n?fopen(n,"w"):0;if(o){fprintf(o,"%ld %ld\n",a,f);fclose(o);}}
''')
    subprocess.check_call(['gcc-14','-O1','-shared','-fPIC','-o',str(cnt),str(out/'count.c'),'-ldl'])
exp={}
for l in (R/'expected/good.tsv').read_text().splitlines()[1:]:
    p=l.split('\t'); exp[p[0]]=(int(p[4]),int(p[5]))
bad={}
for l in (R/'expected/bad.tsv').read_text().splitlines()[1:]:
    p=l.split('\t'); bad[p[0]]=dict(src=p[1],line=int(p[2]),kind=p[3],op=p[4],m=p[6],r=p[7],L=p[8])
LIB={'S29':[], 'S30':['--c-header',str(R/'harness/journal.h')]}
def emit(path,n,good):
    """1本ずつ。検査だけの時間と、C を書くまでの時間と、最大のメモリ。"""
    base=n if good else bad[n]['src']; rec=dict(id=n,file=path.name)
    for q in out.glob(path.stem+'*'): q.unlink()
    if base in LIB:
        rec['emit']=run([comp,'--emit-c-library',str(out/path.stem),str(path)]+LIB[base]); rec['check']=rec['emit']
    else:
        rec['check']=run([comp,'--check',str(path)])
        if rec['check']['rc']==0 or good: rec['emit']=run([comp,'--emit-c17-to',str(out/(path.stem+'.c')),str(path)])
    return rec
def sh(cmd,env=None,limit=300):
    try:
        p=subprocess.run(cmd,capture_output=True,text=True,errors='replace',env={**os.environ,**(env or {})},timeout=limit)
        return dict(rc=p.returncode,out=p.stdout[:1500],err=p.stderr[:1500])
    except subprocess.TimeoutExpired: return dict(rc='timeout',out='',err='')
def build(job):
    """組み立てと実行。時間は測らないので並べて流す。"""
    path,n,good,rec=job; base=n if good else bad[n]['src']
    if rec.get('emit',{}).get('rc')!=0: return rec
    if base in LIB:
        cs=[str(p) for p in sorted(out.glob(path.stem+'*.c'))]+[str(R/f'harness/{base}_main.c')]
        extra=['-I',str(R/'harness'),'-I',str(out),f'-DNL_HEADER="{path.stem}.h"']
    else: cs=[str(out/(path.stem+'.c'))]; extra=[]
    ok=True; S=['-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all']
    for name,cc in (('gcc',['gcc-14','-O2']),('clang',['clang','-O2']),('san',['clang']+S),('gsan',['gcc-14']+S)):
        exe=str(out/(path.stem+'.'+name)); b=sh(cc+['-std=c17','-Wall','-Wextra']+extra+cs+['-o',exe]); rec['b_'+name]=b
        if b['rc']!=0: ok=False; continue
        cf=out/(path.stem+'.cnt')
        r=sh([exe],{'COUNT_OUT':str(cf),'LD_PRELOAD':str(cnt)} if name=='gcc' else {'ASAN_OPTIONS':'detect_leaks=1'},30); rec['r_'+name]=r
        if name=='gcc' and cf.exists(): rec['count']=cf.read_text().split()
        ok&=r['rc']==0; os.unlink(exe)
    if good:
        a,z=exp[n]; rec['want']=a-z; rec['count_ok']=rec.get('count')==[str(a-z)]*2; rec['pass']=ok and rec['count_ok']
    else: rec['ran_ok']=ok
    return rec
res=[]
rp=out/'result.json'
if only and rp.exists(): res=[x for x in json.loads(rp.read_text()) if x['id'] not in only]
jobs=[]
for kind in ('good','bad'):
    for p in sorted((src/kind).glob('*.nl')):
        n=p.stem.split('_')[0]
        if not only or n in only: jobs.append((p,n,kind=='good',emit(p,n,kind=='good')))
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex: done=list(ex.map(build,jobs))
res+=[r if g else r|{'want':bad[n]} for (_,n,g,_),r in zip(jobs,done)]
rp.write_text(json.dumps(res,ensure_ascii=False,indent=1))
