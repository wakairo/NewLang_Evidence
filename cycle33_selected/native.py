# compile accepted programs, run with each allocation failing in turn, ASan+UBSan
import sys,subprocess,os,tempfile,concurrent.futures as F
comp=sys.argv[1]; files=sys.argv[2:]
SH=r'''
#include <stdlib.h>
#include <stdio.h>
void *__real_malloc(size_t); void *__real_calloc(size_t,size_t); void *__real_aligned_alloc(size_t,size_t);
static long n, at=-2; static int hit(void){ if(at==-2){char*e=getenv("FAILAT"); at=e?atol(e):-1;} return n++==at; }
void *__wrap_malloc(size_t s){return hit()?0:__real_malloc(s);} void *__wrap_calloc(size_t a,size_t b){return hit()?0:__real_calloc(a,b);}
void *__wrap_aligned_alloc(size_t a,size_t b){return hit()?0:__real_aligned_alloc(a,b);}
__attribute__((destructor)) static void fin(void){ fprintf(stderr,"ALLOCS %ld\n",n); }
'''
open('/tmp/shim.c','w').write(SH)
def one(f):
    d=tempfile.mkdtemp(); c=d+'/o.c'
    p=subprocess.run([comp,'--emit-c17-to',c,f],capture_output=True,text=True)
    if p.returncode: return f,'emit %d'%p.returncode
    p=subprocess.run(['gcc-14','-std=c17','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=calloc,--wrap=aligned_alloc',c,'/tmp/shim.c','-o',d+'/x'],capture_output=True,text=True)
    if p.returncode: return f,'gcc '+p.stderr[:300]
    k=-1; runs=0
    while True:
        r=subprocess.run([d+'/x'],capture_output=True,text=True,env={**os.environ,'FAILAT':str(k),'ASAN_OPTIONS':'detect_leaks=1'})
        runs+=1
        if r.returncode: return f,f'RUN FAIL at={k} rc={r.returncode} '+r.stderr[:400]
        if k==-1: total=int(r.stderr.split('ALLOCS ')[1].split()[0])
        k+=1
        if k>=min(total,12): break
    subprocess.run(['rm','-rf',d]); return f,f'ok runs={runs} allocs={total}'
with F.ThreadPoolExecutor(4) as ex:
    for f,r in ex.map(one,files): print('/'.join(f.split('/')[-2:]),r)
