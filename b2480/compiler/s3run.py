"""Run V's fixed cases on a program that the copy of the real compiler emitted.
usage: s3run.py NEWLANGC V2480 PROG.nl KIND [O2|ASAN ...]"""
import json,sys,re,subprocess,tempfile,os,collections
from concurrent.futures import ThreadPoolExecutor
HOST=r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int cnt; static void *live[1<<16]; static size_t nlive;
uint32_t nl_b2480_in(void){ unsigned x; return scanf("%u",&x)==1?x:0; }
void nl_b2480_out(uint32_t v){ printf("%u\n",v); }
void *h_alloc(size_t n){ char w[16],l[4096]; snprintf(w,16,",%d,",++cnt); snprintf(l,4096,",%s,",getenv("FAIL")); if(strstr(l,w)){fprintf(stderr,"N%d ",cnt);return 0;} fprintf(stderr,"A%d ",cnt); return live[cnt]=malloc(n); }
void h_free(void*p){ for(int i=cnt;p&&i>0;--i) if(live[i]==p){live[i]=0;fprintf(stderr,"F%d ",i);break;} free(p); }
'''
def enc(c): return [x for o in c['ops'] for x in [ord(o[0])]+[int(n) for n in re.findall(r'\d+',o[1:])]]+[0]
def dec(xs):
    o=[];cur=[]
    for x in xs:
        if x==1010: o.append(' '.join(cur)); cur=[]
        else: cur.append('-1' if x==1999 else chr(x-1000) if x>=1000 else str(x))
    return o
def emit(nc,nl,d):
    r=subprocess.run([nc,'--emit-c17-to',d+'/p.c',nl],capture_output=True,text=True)
    if r.returncode: return (r.stderr or r.stdout).strip().splitlines()[0]
    s=open(d+'/p.c').read(); assert '= malloc;' in s and '= free;' in s
    open(d+'/p.c','w').write(s.replace('= malloc;','= h_alloc;').replace('= free;','= h_free;').replace('#include <stdlib.h>','#include <stdlib.h>\nvoid *h_alloc(size_t); void h_free(void *);',1))
    open(d+'/h.c','w').write(HOST)
FL={'O2':['-O2'],'ASAN':['-O1','-g','-fsanitize=address,undefined']}
def run(d,cases,fl,shift):
    subprocess.run(['gcc-14','-std=c17','-w',*FL[fl],d+'/p.c',d+'/h.c','-o',d+'/x'],check=True)
    n=collections.Counter(); first={}
    def one(c):
        with tempfile.TemporaryFile('w+') as fo, tempfile.TemporaryFile('w+') as fe:
            p=subprocess.run(['prlimit','--cpu=2',f'--fsize={1<<20}',d+'/x'],input=' '.join(map(str,enc(c))),stdout=fo,stderr=fe,text=True,env=dict(os.environ,FAIL=','.join(str(f+shift) for f in c['fail'])))
            fo.seek(0); fe.seek(0); so=fo.read(); se=fe.read()
        if p.returncode<0: return 'does not end',c['name']
        if 'Sanitizer' in se or 'runtime error' in se: return 'SANITIZER',c['name']
        tr=[f'{a}{int(b)-shift}' for a,b in re.findall(r'\b([ANF])(\d+) ',se) if int(b)>shift]
        if p.returncode: return 'exit %d'%p.returncode,c['name']
        if dec([int(l) for l in so.split()])!=c['out']: return 'output differs',c['name']
        return ('same' if tr==c['trace'] else 'trace differs'),c['name']
    with ThreadPoolExecutor(3) as ex:
        for k,m in ex.map(one,cases): n[k]+=1; first.setdefault(k,m)
    return dict(n),{k:v for k,v in first.items() if k!='same'}
if __name__=='__main__':
    nc,V,nl,kind,*fl=sys.argv[1:]
    cs=[json.loads(l) for l in open(f'{V}/cases-{kind}.jsonl')]
    with tempfile.TemporaryDirectory() as d:
        e=emit(nc,nl,d)
        if e: print('NOT EMITTED',e); sys.exit(1)
        for f in fl or ['O2','ASAN']: print(os.path.basename(nl),kind,f,len(cs),*run(d,cs,f,2),flush=True)
