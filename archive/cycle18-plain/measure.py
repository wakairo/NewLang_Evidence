"""measure.py COMPILER DIR : CHECK, the C, and a run against the references under ASan and UBSan."""
import sys,pathlib,subprocess,time,re,random,resource,ctypes,os,tempfile
from concurrent.futures import ThreadPoolExecutor
import pank; from check import load
CC='/tmp/w/bin14/cc' if os.path.exists('/tmp/w/bin14/cc') else 'cc'
CT={**{f'u{b}':f'uint{b}_t' for b in(8,16,32,64)},**{f'm{b}':f'uint{b}_t' for b in(8,16,32,64)},**{f'i{b}':f'int{b}_t' for b in(8,16,32,64)},'usize':'size_t','bool':'bool'}
def lit(t,v): return str(v).lower() if t=='bool' else ('(-%dLL-1)'%(2**63-1) if v==-2**63 else f'{v}{"ULL" if v>=0 and t[0]!="i" else "LL"}')
def driver(p,m,header):
    o=[f'#include "{header}"','#include <stdio.h>','#include <stdlib.h>','#include <string.h>','static int bad;','#define T(c) do{ if(!(c)){ printf("case %d line %d\\n",n,__LINE__); bad++; } }while(0)']; calls=[]; n=0
    for name,args,res,outs in m.cases(random.Random(18)):
        ps,r=p.p.fns[name][:2]; d=[];a=[];c=[];k=0; f=[]
        for i,(x,(pn,pt)) in enumerate(zip(args,ps)):
            if isinstance(x,tuple):
                vs=[x[2]] if x[0]=='ref' else x[2]; t=CT[x[1]]
                d.append(f'static const {t} i{n}_{i}[]={{{",".join(lit(x[1],v) for v in vs) or 0}}};')
                f.append(f'{t}*a{i}=malloc({len(vs)}*sizeof({t})+!{len(vs)}); memcpy(a{i},i{n}_{i},{len(vs)}*sizeof({t}));'); a.append(f'a{i}')
                if x[0]!='ref': a.append(str(len(vs)))
                if x[0]!='in':
                    w=outs[k] if k<len(outs) else None; k+=1
                    for j,v in enumerate(w or []):
                        if v is not None: c.append((i,j,x[1],v))
            else: a.append(lit(pt,x))
        e=[]
        for i in sorted({i for i,*_ in c}):
            cs=[(j,t,v) for q,j,t,v in c if q==i]; t=cs[0][1]
            if [j for j,_,_ in cs]==list(range(len(cs))):
                d.append(f'static const {CT[t]} w{n}_{i}[]={{{",".join(lit(t,v) for _,_,v in cs)}}};'); e.append(f'T(!memcmp(a{i},w{n}_{i},sizeof w{n}_{i}));')
            else: e+= [f'T(a{i}[{j}]=={lit(t,v)});' for j,_,v in cs]
        q=f'T(r!={lit(r,res[1])});' if isinstance(res,tuple) else '' if res is None else f'T(r=={lit(r,res)});'
        fr=''.join(f'free(a{i});' for i,x in enumerate(args) if isinstance(x,tuple))
        o+=d+[f'static void c{n}(void){{int n={n};{"".join(f)} {"" if r=="unit" else CT[r]+" r="}{name}({",".join(a)}); {q}{"".join(e)}{fr}}}']; calls.append(f'c{n}();'); n+=1
    return '\n'.join(o+['int main(void){'+''.join(calls)+f'printf("{n} runs, %d bad\\n",bad);return bad!=0;}}'])
def sh(c,**k):
    t=time.time()
    try: r=subprocess.run(c,capture_output=True,text=True,timeout=k.get('timeout',120),preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_AS,(k.get('mem',4)<<30,)*2) if k.get('mem',4) else None)
    except subprocess.TimeoutExpired: return 124,'','time limit',time.time()-t
    return r.returncode,r.stdout,r.stderr,time.time()-t
def one(comp,nl):
    c,o,e,t=sh([comp,'--check',str(nl)])
    d=(o+e).strip()
    if c: return nl.stem,c,t,' '.join(d.split())[:420]
    w=pathlib.Path(tempfile.mkdtemp()); c,o,e,t2=sh([comp,'--emit-c-library',str(w/'lib'),str(nl)])
    if c: return nl.stem,c,t2,'C: '+(o+e)[:300]
    h=next(w.glob('*.h')).name; p=pank.Program(nl.read_text()); (w/'d.c').write_text(driver(p,load(nl.with_suffix('.py')),h))
    c,o,e,_=sh([CC,'-std=c17','-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I',str(w),*map(str,w.glob('*.c')),'-o',str(w/'x'),'-lm'],mem=0,timeout=300)
    if c: return nl.stem,'cc',t,e[:600]
    c,o,e,_=sh([str(w/'x')],mem=0); return nl.stem,c,t,f'C {t2:.2f}s; '+(o+e)[-300:].strip()
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(lambda f:one(sys.argv[1],f),sorted(pathlib.Path(sys.argv[2]).glob('*.nl'))): print(*[f'{x:.2f}' if isinstance(x,float) else x for x in r],flush=True)
