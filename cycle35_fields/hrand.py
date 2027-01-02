"""hrand.py COMPILER SEED N: random loops that carry heap arrays, judged by running them (#2688).
An accepted program has to run clean under ASan and UBSan with each allocation failing in turn."""
import random,subprocess,sys,tempfile,os,re,collections
from concurrent.futures import ThreadPoolExecutor
C,SEED,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); CNT=collections.Counter()
HEAD='struct Buf { data: HeapArray<u8>, used: usize }\nfn blur(n: usize) -> usize { n }\n'
def gen(seed):
    r=random.Random(seed); two=r.random()<.5; boxed=r.random()<.45; cnt=[0]
    def new(): cnt[0]+=1; return f'v{cnt[0]}'
    L=lambda: r.choice(['usize(0)','usize(1)','usize(2)','usize(3)','usize(4)','n','n + usize(1)','m'])
    def idx(ctx): return r.choice(['usize(0)','usize(1)','usize(2)','i','m']+[f'{u}' for u in ctx['nums']])
    def read(a,ctx):
        v,k=new(),idx(ctx); body=f'read(element(q, {k}))'
        if r.random()<.45: body=f'if ({k} < len(q)) {{ {body} }} else {{ u8(0) }}'
        return f'let {v} = loan_read({a}) {{ |r| let q = array_span(r); {body} }}; '
    def write(a,ctx):
        k=idx(ctx); body=f'store(element(q, {k}), u8(3))'
        if r.random()<.45: body=f'if ({k} < len(q)) {{ {body} }} else {{ unit }}'
        return f'loan_write({a}) {{ |w| let q = array_span(w); {body} }}; '
    # state: arrays (names) held; ends with continue/break
    def leave(st,ctx,kind):
        a=list(st)
        if r.random()<.35: r.shuffle(a)
        if r.random()<.03 and len(a)>1: a[1]=a[0]
        u=ctx['nums'] or ['usize(0)']
        num=r.choice([r.choice(u),r.choice(u)+' % usize(3)','usize(1)','usize(0)','usize(2)'])
        slots=[f'Buf {{ data: {a[0]}, used: {num} }}' if boxed else a[0]]+a[1:]
        if kind=='continue': return f'continue({", ".join(slots)}, i + usize(1));'
        rest=''.join(f'release_heap({x}); ' for x in a[1:] if r.random()>.03)
        if kind=='return': return f'{rest}release_heap({a[0]}); return usize(1);' if r.random()>.03 else f'{rest}return usize(1);'
        return f'{rest}break {slots[0]};'
    def block(st,ctx,depth):
        s=''
        for _ in range(r.randint(0,3)):
            k=r.random(); a=r.choice(st)
            if k<.35: s+=read(a,ctx)
            elif k<.55: s+=write(a,ctx)
            elif k<.65: v=new(); s+=f'let {v} = loan_read({a}) {{ |r| len(array_span(r)) }}; '; ctx=dict(nums=ctx['nums']+[v])
            elif k<.85 and depth:
                z=new(); rel=r.random()>.04
                if r.random()<.5: # exchange in place
                    o=new(); t=f'let {o} = loan_write({a}) {{ |w| replace(w, {z}) }}; '+(f'release_heap({o}); ' if rel else ''); st2=st
                else: t=f'release_heap({a}); ' if rel else ''; st2=[z if x==a else x for x in st]
                return s+f'match try_heap_array<u8>({L()}) {{ None => {{ {leave(st,ctx,r.choice(["continue","break","return"]))} }}, Some({z}) => {{ {t}{block(st2,ctx,depth-1)} }}, }}'
            elif depth:
                return s+f'if ({r.choice(["c","i < m","m < n"])}) {{ {block(st,ctx,depth-1)} }} else {{ {block(st,ctx,depth-1)} }}'
        return s+leave(st,ctx,r.choice(['continue']*4+['break','return']))
    init=['h']+(['k'] if two else []); first='Buf { data: h, used: '+r.choice(['usize(1)','usize(0)','m'])+' }' if boxed else 'h'
    names=['x']+(['y'] if two else []); op=''; st=list(names); ctx=dict(nums=[])
    if boxed: op='let Buf { data: xd, used: xu } = x; '; st[0]='xd'; ctx['nums']=['xu']
    brk='break x;' if not two else 'release_heap(y); break x;'
    loop=f'loop (x = {first}{", y = k" if two else ""}, i = usize(0)) {{ if (i < n) {{ {op}{block(st,ctx,3)} }} else {{ {brk} }} }}'
    end='let Buf { data: td, used: tu } = t; '+read('td',dict(nums=['tu']))+'release_heap(td); ' if boxed else read('t',dict(nums=[]))+'release_heap(t); '
    if r.random()<.35:
        ret='Buf' if boxed else 'HeapArray<u8>'
        if 'return' in loop: body=f'let t = {loop}; {end}'; fn=''
        else: fn=f'fn way(h: HeapArray<u8>, {"k: HeapArray<u8>, " if two else ""}n: usize, m: usize, c: bool) -> {ret} {{ {loop} }}\n'; body=f'let t = way(h, {"k, " if two else ""}n, m, c); {end}'
    else: fn=''; body=f'let t = {loop}; {end}'
    inner=f'{body}usize(2)'
    if two: inner=f'match try_heap_array<u8>({L()}) {{ None => {{ release_heap(h); usize(0) }}, Some(k) => {{ {inner} }}, }}'
    calls=''.join(f'let r{j} = go(blur(usize({a})), blur(usize({b})), {q}); ' for j,(a,b,q) in enumerate([(0,0,'true'),(3,1,'true'),(3,2,'false'),(5,0,'false')]))
    return HEAD+fn+f'fn go(n: usize, m: usize, c: bool) -> usize {{ if (n < usize(9)) {{ unit }} else {{ return usize(0); }}; match try_heap_array<u8>({L()}) {{ None => {{ usize(0) }}, Some(h) => {{ {inner} }}, }} }}\nfn main() -> unit {{ {calls}unit }}\n'
WRAP='''#include <stdlib.h>
#include <stdio.h>
void*__real_calloc(size_t,size_t);static int k;void*__wrap_calloc(size_t a,size_t b){const char*e=getenv("F");if(e&&atoi(e)==++k)return 0;return __real_calloc(a,b);}'''
W=tempfile.mkdtemp(); open(W+'/w.c','w').write(WRAP)
def one(s):
    t=gen(s); f=f'{W}/{s}'; open(f+'.nl','w').write(t)
    r=subprocess.run([C,'--check',f+'.nl'],capture_output=True,text=True)
    if r.returncode:
        m=re.search(r'\[([A-Z0-9-]+)\]',r.stderr); k=m.group(1) if m else 'CRASH'
        out=(k,t if k in('CRASH',) or 'internal' in r.stderr else None,r.stderr)
    else:
        e=subprocess.run([C,f+'.nl'],capture_output=True,text=True)
        if e.returncode: return 'NO C',t,e.stderr
        open(f+'.c','w').write(e.stdout)
        g=subprocess.run(['gcc','-std=c17','-O1','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all',f+'.c',W+'/w.c','-Wl,--wrap=calloc','-o',f],capture_output=True,text=True)
        if g.returncode: return 'C17 FAILS',t,g.stderr
        out=('accepted',None,'')
        for k in range(0,8):
            x=subprocess.run([f],env=dict(os.environ,F=str(k)),capture_output=True,text=True,timeout=20)
            if x.returncode: out=('WRONG ACCEPTED',t,x.stderr[:600]); break
    for q in('.nl','.c',''):
        if os.path.exists(f+q): os.unlink(f+q)
    return out
if __name__=='__main__':
    shown=0
    with ThreadPoolExecutor(4) as p:
        for s,(k,t,e) in zip(range(SEED,SEED+N),p.map(one,range(SEED,SEED+N))):
            CNT[k]+=1
            if t and shown<2: shown+=1; print('SEED',s,k,t,e[:700])
    print(CNT.most_common())
