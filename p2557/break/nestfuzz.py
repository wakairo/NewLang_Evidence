"""nestfuzz.py NEWLANGC N SEED: a loop that never continues is a block. Compare both spellings.
More accepted as a loop than as a block is suspicious; so is another value."""
import random,subprocess,sys,os,tempfile
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
C,N,SEED=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def gen(seed):
    r=random.Random(seed); k=[0]
    def name(): k[0]+=1; return f'v{k[0]}'
    def val(sc,d=0):
        c=r.randrange(6)
        if c<3 or d>1: return r.choice(sc)
        if c==3: return f'usize({r.randrange(9)})'
        if c==4:
            a=val(sc,2); return '{ %s %% usize(%d) }'%(a,r.randrange(1,9))
        return '{ if (%s) { %s } else { %s } }'%(cond(sc),val(sc,2),val(sc,2)) if 0 else r.choice(sc)
    def cond(sc): return f'{r.choice(sc)} {r.choice(["<","<=","==","!=",">"])} {r.choice(sc+["usize(4)","usize(7)"])}'
    def stmts(sc,depth,n,inn):
        sc=list(sc); o=[]
        for _ in range(n):
            c=r.randrange(12)
            if c==0: x=name(); o.append(f'let {x} = {val(sc)};'); sc.append(x)
            elif c==1: o.append(f'loan_write(w) {{ |s| store(s, {val(sc)}) }};')
            elif c==2: x=name(); o.append(f'let {x} = w;'); sc.append(x)
            elif c==3: x=name(); e=r.choice(sc); o.append(f'let {x} = if ({e} < len(b)) {{ read(element(b, {e})) }} else {{ usize(1) }};'); sc.append(x)
            elif c==4 and r.random()<.15: o.append(f'let {name()} = read(element(b, {r.choice(sc)}));')
            elif c==5: o.append(f'if ({cond(sc)}) {{ return {val(sc)}; }} else {{ unit }};')
            elif c==6: e=r.choice(sc); o.append(f'assert({cond(sc)});') if r.random()<.3 else None
            elif c==7: x=name(); e=r.choice(sc);y=name(); o.append(f'let {x} = if ({e} < usize(100)) {{ {e} + usize(1) }} else {{ {e} }};'); sc.append(x)
            elif depth<2: x=name(); o.append(f'let {x} = '+inner(sc,depth+1)+';'); sc.append(x)
        return [q for q in o if q],sc
    def inner(sc,depth):
        ps=[]; sc2=list(sc)
        for _ in range(r.randrange(3)): x=name(); ps.append((x,val(sc))); sc2.append(x)
        o,sc3=stmts(sc2,depth,r.randrange(1,4),True)
        if r.random()<.5: e='\x01if (%s) { \x02%s\x03 } else { \x02%s\x03 }\x04'%(cond(sc3),val(sc3),val(sc3))
        else: e='\x02%s\x03'%val(sc3)
        return '\x05'+'\x06'.join(f'{x}\x07{v}' for x,v in ps)+'\x08'+' '.join(o)+' '+e+'\x0e'
    a,sc=stmts(['i','n'],0,r.randrange(1,4),True); b_=inner(sc,1); x=name()
    b,sc=stmts(sc+[x],0,r.randrange(0,3),True)
    t=f'fn work(b: span<read,usize>, n: usize) -> usize {{ let w = usize({r.randrange(9)}); loop (i = usize({r.randrange(3)})) {{ '+' '.join(a)+f' let {x} = '+b_+'; '+' '.join(b)+f' if (i < n) {{ if (i < usize(6)) {{ continue(i + usize(1)); }} else {{ break {r.choice(sc)}; }} }} else {{ break {r.choice(sc)}; }} }} }}\n'
    return t
def loop(t):
    import re
    t=t.replace('\x05','loop (').replace('\x06',', ').replace('\x07',' = ').replace('\x08',') { ').replace('\x0e',' }').replace('\x01','').replace('\x04','').replace('\x02','break ').replace('\x03',';')
    return t
def block(t):
    out='';i=0
    while i<len(t):
        if t[i]=='\x05':
            j=t.index('\x08',i); ps=[p.split('\x07') for p in t[i+1:j].split('\x06') if p]
            out+='{ '+' '.join(f'let {a} = {v};' for a,v in ps)+' '; i=j+1; continue
        out+={'\x0e':' }'}.get(t[i],'' if t[i] in '\x01\x02\x03\x04' else t[i]); i+=1
    return out
MAIN=r'''
#include <stdio.h>
#include <stdlib.h>
#include <signal.h>
#include <unistd.h>
#include <sys/wait.h>
#include "@H@"
int main(void){ size_t d[8]={3,0,7,1,9,2,5,4}; for(size_t n=0;n<9;n++) for(size_t l=8;l<9;l++){ fflush(stdout); pid_t p=fork(); if(!p){ size_t v=work(d,l,n); printf("%zu ",v); fflush(stdout); _exit(0);} int s; waitpid(p,&s,0); if(s) printf("T%d ",s&127);} }
'''
def run(f,t):
    open(f,'w').write(t); q=subprocess.run([C,'--check',f],capture_output=True,text=True)
    if q.returncode: return q.returncode,q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else '?',None
    b=subprocess.run([C,f],capture_output=True,text=True)
    if b.returncode: return 0,'NOC',None
    open(f+'.c','w').write(b.stdout)
    z=subprocess.run(['clang','-std=c17','-w','-O0','-fsanitize=address,undefined','-fno-sanitize-recover=all',f+'.c','-o',f+'.x'],capture_output=True,text=True)
    if z.returncode: return 0,'CC '+z.stderr[:200],None
    return 0,'',None if z.returncode else [subprocess.run([f+'.x',str(0)],capture_output=True,timeout=10).returncode]
def drive(t):
    calls=' '.join(f'let r{n} = work(array_span(a), usize({n})); print_it(r{n});' for n in range(0))
    return t
def one(s):
    t=gen(s)
    with tempfile.TemporaryDirectory() as d:
        # main folds the answers of the seven n into an assert whose expected value comes from the block spelling
        out=[]
        for k,g in enumerate((loop,block)):
            body=g(t); m='fn main() -> unit { let a = Array<usize,8>('+', '.join(f'usize({x})' for x in (3,0,7,1,9,2,5,4))+'); loan_read(a) { |s| all(array_span(s)) }; }\n'
            f=f'{d}/{k}.nl'
            src=body+'fn all(b: span<read,usize>) -> unit { unit }\nfn main() -> unit { unit }\n'
            open(f,'w').write(src); q=subprocess.run([C,'--check',f],capture_output=True,text=True)
            out.append((q.returncode,q.stderr.split('[')[1].split(']')[0] if q.returncode and '[' in q.stderr else '',body))
        res=(out[0][0],out[1][0])
        vals=None
        if res[0]==0:
            vals=[]
            for k in (0,1):
                if out[k][0]: vals.append(None); continue
                f=f'{d}/l{k}.nl'; open(f,'w').write('export(c) '+out[k][2].replace('b: span','nonnull b: span',1))
                q=subprocess.run([C,'--emit-c-library',f'{d}/o{k}',f],capture_output=True,text=True)
                if q.returncode: vals.append('NOC '+q.stderr[:150]); continue
                fs=[f'{d}/o{k}.c'] if os.path.exists(f'{d}/o{k}.c') else sorted(os.path.join(p,x) for p,_,y in os.walk(d) for x in y if f'o{k}' in os.path.join(p,x) and x.endswith(('.c','.h')))
                H=[os.path.join(p,x) for p,_,y in os.walk(d) for x in y if x.endswith('.h') and f'o{k}' in x]
                open(f'{d}/m{k}.c','w').write(MAIN.replace("@H@",H[0]))
                z=subprocess.run(['clang','-std=gnu17','-w','-O0','-fsanitize=address,undefined','-fno-sanitize-recover=all',f'-I{d}/o{k}',f'{d}/m{k}.c',*[x for x in fs if x.endswith('.c')],'-o',f'{d}/x{k}'],capture_output=True,text=True)
                if z.returncode: vals.append('CC '+z.stderr[:300]); continue
                w=subprocess.run([f'{d}/x{k}'],capture_output=True,text=True,timeout=60); vals.append((w.stdout,w.stderr.replace('NewLang: assertion failed\n','')[:200]))
        return s,res,out[0][1],out[1][1],vals,out[0][2]
c=Counter(); bad=[]
with ThreadPoolExecutor(4) as x:
    for s,res,e0,e1,v,src in x.map(one,range(SEED,SEED+N)):
        k=(res, e0 if res[0] else '', e1 if res[1] else '')
        if v: k+=('same' if v[0]==v[1] and isinstance(v[0],tuple) and not v[0][1] else 'DIFF' if v[1] is not None else 'loop only',)
        c[k]+=1
        if v and (v[0]!=v[1] or not isinstance(v[0],tuple) or v[0][1]): bad.append((s,v,src))
for k,n in c.most_common(): print(n,k)
for b in bad[:4]: print(b)
