"""python3 v.py V2480_DIR : run V's fixed cases through the model (native, ASan) and the faults."""
import json, sys, re, subprocess, tempfile, os, collections
from concurrent.futures import ThreadPoolExecutor
from mini import *; from run import *; import vlist as L
R=sys.argv[1]; CC='gcc-14'
CASES={k:[json.loads(l) for l in open(f'{R}/cases-{k}.jsonl')] for k in ('core','ext','change1','change2','change3')}
def enc(c): return [x for o in c['ops'] for x in [ord(o[0])]+[int(n) for n in re.findall(r'\d+',o[1:])]]+[0]
def dec(xs):
    o=[];cur=[]
    for x in xs:
        if x==1010: o.append(' '.join(cur)); cur=[]
        else: cur.append('-1' if x==1999 else chr(x-1000) if x>=1000 else str(x))
    return o
HOST=r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int nl_argc, nl_at=2, cnt; static char **nl_argv; static int *in; static size_t nin, iin; static void *live[1<<16];
uint32_t nl_input(void){ return iin<nin?(uint32_t)in[iin++]:0; }
void nl_out(uint32_t v){ printf("%u\n",v); }
void *nl_alloc(size_t n){ char w[16],l[4096]; snprintf(w,16,",%d,",++cnt); snprintf(l,4096,",%s,",getenv("FAIL")); if(strstr(l,w)){fprintf(stderr,"N%d ",cnt);return 0;} fprintf(stderr,"A%d ",cnt); return live[cnt]=malloc(n); }
static void nl_free(void*p){ for(int i=cnt;p&&i>0;--i) if(live[i]==p){live[i]=0;fprintf(stderr,"F%d ",i);break;} free(p); }
#define free nl_free
'''
MAIN='\nint main(void){ int x; in=malloc(sizeof(int)*100000); while(scanf("%d",&x)==1) in[nin++]=x; f_main(); (free)(0); for(size_t i=0;i<1;i++){int*q=in; in=0;\n#undef free\n free(q);} return 0; }\n'
def build(ck,d,flags):
    body=Gen(ck).program(); i=body.index('typedef uintptr_t V;')
    src=HOST+'#define HOST\n'+body.replace('#ifndef HOST\nstatic int nl_argc','#if 0\nstatic int nl_argc')+MAIN
    open(d+'/x.c','w').write(src)
    r=subprocess.run([CC,'-std=c17','-Wall','-Wno-unused',*flags,d+'/x.c','-o',d+'/x'],capture_output=True,text=True); assert r.returncode==0,r.stderr
def runs(ck,cases,flags,shift=0):
    n=collections.Counter(); first={}
    with tempfile.TemporaryDirectory() as d:
        build(ck,d,flags)
        def one(c):
            with tempfile.TemporaryFile('w+') as fo, tempfile.TemporaryFile('w+') as fe:     # a broken list may loop for ever
                p=subprocess.run(['prlimit','--cpu=1',f'--fsize={1<<20}',d+'/x'],input=' '.join(map(str,enc(c))),stdout=fo,stderr=fe,text=True,
                    env=dict(os.environ,FAIL=','.join(str(f+shift) for f in c['fail'])))
                fo.seek(0); fe.seek(0); p.stdout=fo.read(); p.stderr=fe.read()
            if p.returncode<0: return 'does not end',c['name']
            out=dec([int(l) for l in p.stdout.split()]); tr=re.findall(r'\b([ANF])(\d+) ',p.stderr)
            tr=[f'{a}{int(b)-shift}' for a,b in tr if int(b)>shift]
            if 'AddressSanitizer' in p.stderr and p.returncode!=3: k='SANITIZER'
            elif p.returncode==3: k='trap: nodes left'
            elif p.returncode: k='exit %d'%p.returncode
            elif out!=c['out']: k='output differs'
            elif tr!=c['trace']: k='trace differs'
            else: k='same'
            return k,c['name']
        with ThreadPoolExecutor(4) as ex:
            for k,m in ex.map(one,cases): n[k]+=1; first.setdefault(k,m)
    return dict(n),first
SAN=('-O1','-fsanitize=address,undefined')
if __name__=='__main__':
    what=sys.argv[2] if len(sys.argv)>2 else 'all'
    if what in ('all','good'):
        for name,src,kind,sh in [('core','CORE','core',0)]+[(k,k,k,0) for k in L.CH]+[('ext','EXT','ext',2)]:
            c=Checker(parse(L.CH.get(src) or getattr(L,src))); st=c.check(); cs=CASES[kind]
            for fl in (('-O2',),SAN): print(name,'accepted',st,fl[-1],len(cs),runs(c,cs,fl,sh)[0],flush=True)
    if what in ('all','bad'):
        half=int(sys.argv[3])
        for k,src in list(L.F.items())[half::2]:
            c=Checker(parse(src))
            try: c.check()
            except Reject as e: print(f'{k:28} static: {e}'); continue
            kind,sh=('ext',2) if k[0]=='X' else ('core',0)
            n,f=runs(c,[x for x in CASES[kind] if x['name']!='many'],SAN,sh); 
            ref=0
            for x in CASES[kind]:
                if x['name']=='many': continue
                q=Run(c.prog,enc(x),[z+sh for z in x['fail']],limit=20000)
                try: q.main()
                except (Trap,Limit): pass
                except UB as e: print('MODEL UB',k,x['name'],e)
                ref+=q.stat['refused']>0
            print(f'{k:28} accepted; cases with a refused release: {ref}; run:',n,{a:b for a,b in f.items() if a!='same'},flush=True)
