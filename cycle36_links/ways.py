"""ways.py OLD NEW BARE SEED N : functions that write on some ways. What NEW or BARE accepts runs under ASan.
OLD: the main before. BARE: the version without bodies."""
import random,subprocess,sys,os,collections,tempfile
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'
def body(r,fs,depth,links):
    """statements; links: names of pointers that can be followed"""
    out=[]
    for _ in range(r.randint(1,3)):
        k=r.random(); p=r.choice(links); i=body.i=body.i+1
        W=f'let w{i} = ref_from_ptr(write, {p}, s); '
        if k<.30: out.append('{ '+W+f'store(w{i}@k, {r.choice(["v","u8(0)","u8(1)","u8(2)","u8(3)","u8(9)"])}) }};')
        elif k<.55:
            x=r.choice([f'{OP}::None',f'{OP}::Some({r.choice(links)})','o'])
            out.append('{ '+W+f'let o{i} = replace(w{i}@next, {x}); unit }};')
        elif k<.68 and depth<2: out.append(f'if ({r.choice(["c","e"])}) {{ {body(r,fs,depth+1,links)} }} else {{ {body(r,fs,depth+1,links) if r.random()<.6 else "unit"} }};')
        elif k<.80 and depth<2:
            what=r.choice(['o',f'{{ let r{i} = ref_from_ptr(read, {p}, s); read(r{i}@next) }}'])
            out.append(f'match {what} {{ None => {{ {body(r,fs,depth+1,links) if r.random()<.5 else "unit"} }}, Some(n{i}) => {{ {body(r,fs,depth+1,links+[f"n{i}"])} }}, }};')
        elif k<.86: out.append(f'if (c) {{ return unit; }} else {{ unit }};')
        elif fs: out.append(call(r,fs,links,['o',f'{OP}::None',f'{OP}::Some({p})'],['c','e','true','false'],['v','u8(2)']))
    return ' '.join(out)+' unit'
body.i=0
def call(r,fs,links,opts,bools,vals):
    a,b=(r.sample(links,2) if len(links)>1 and r.random()<.9 else [r.choice(links)]*2)
    return f'{r.choice(fs)}({a}, {b}, {r.choice(opts)}, {r.choice(vals)}, {r.choice(bools)}, {r.choice(bools)}, s);'
def make(seed):
    r=random.Random(seed); body.i=0
    src='struct N { k: u8, next: '+OP+' }\n'; fs=[]
    for j in range(r.randint(1,3)):
        b=body(r,fs,0,['p','q'])
        src+=f'fn f{j}(p: ptr<N>, q: ptr<N>, o: {OP}, v: u8, c: bool, e: bool, s: ref<read,LifetimeDomain>) -> unit {{ {b} }}\n'; fs.append(f'f{j}')
    src+=f'fn getk(a: ptr<N>, s: ref<read,LifetimeDomain>) -> u8 {{ let r = ref_from_ptr(read, a, s); read(r@k) }}\n'
    src+=f'fn getn(a: ptr<N>, s: ref<read,LifetimeDomain>) -> {OP} {{ let r = ref_from_ptr(read, a, s); read(r@next) }}\n'
    names=['a','b','d']; held=[]
    def kill(x): return f'let z{x} = loan_exclusive_read(dm) {{ |x| destroy({x}, x) }}; deallocate(m{x}, erase_slot<N>(z{x}));'
    def use(x,i,deep):
        t=f'let t{i} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; '
        rd=lambda q:f'let k{i} = loan_read(dm) {{ |s| getk({q}, s) }}; '+t+f'loan_read(t{i}) {{ |z| read(element(array_span(z), usize(k{i}))) }}'
        if not deep: return f'{{ {rd(x)} }}'
        ln=f'loan_read(dm) {{ |s| let r = ref_from_ptr(read, {x}, s); read(r@next) }}'
        return f'match {ln} {{ None => {{ u8(0) }}, Some(h{i}) => {{ loan_read(dm) {{ |s| getk(h{i}, s) }} }}, }}' if r.random()<.6 else f'match {ln} {{ None => {{ u8(0) }}, Some(h{i}) => {{ {rd(f"h{i}")} }}, }}'
    live=names[:]; st=[]; res=[]
    def opts(): return [f'{OP}::None','lo']+[f'{OP}::Some({x})' for x in live]
    for i in range(r.randint(1,4)):
        st.append(f'loan_read(dm) {{ |s| {call(r,fs,live,opts(),["c0","c1","true","false"],["u8(1)","u8(2)","u8(200)"])} unit }};')
    dead=[]
    if r.random()<.5: 
        x=r.choice(names); live=[y for y in names if y!=x]; st.append(kill(x)); dead=[x]
    for i in range(r.randint(1,2)):
        st.append(f'let u{i} = {use(r.choice(live),i,r.random()<.6)};'); res.append(f'u{i}')
    inner='let lo = if (c1) { '+OP+f'::Some({r.choice(names)}) }} else {{ {OP}::None }}; '+' '.join(st)+' '+' '.join(kill(x) for x in names if x not in dead)+' '+res[0]
    for j,x in reversed(list(enumerate(names))):
        init=r.choice([f'{OP}::None']+[f'{OP}::Some({y})' for y in names[:j]])
        clean=' '.join(kill(y) for y in names[:j])
        inner=f'match try_allocate_one<N>() {{ None => {{ {clean} u8(0) }}, Some(g{x}) => {{ let OneBacking {{ allocation: m{x}, raw: w{x} }} = g{x}; let e{x} = into_slot<N>(w{x}); let {x} = loan_read(dm) {{ |s| initialize(e{x}, N {{ k: u8({r.choice([0,1,2,200])}), next: {init} }}, s) }}; {inner} }}, }}'
    src+=f'export(c) fn go(c0: bool, c1: bool) -> u8 {{ let dm = lifetime_domain(); let out = {inner}; finalize_domain(dm); out }}\nfn main() -> unit {{ unit }}\n'
    return src
make_all=make
def make(seed):
    src=make_all(seed)
    if os.environ.get('ONE')!='1': return src
    r=random.Random(seed*7+1); import re
    bad=[m.start() for m in re.finditer(r'u8\((?:200|9)\)',src)]; keep=r.choice(bad) if bad else -1
    src=re.sub(r'u8\((?:200|9)\)',lambda m:m.group() if m.start()==keep else 'u8(%d)'%r.choice([0,1,2,3]),src)
    return re.sub(r'loan_read\(dm\) \{ \|s\| getk\((\w+), s\) \}',lambda m:m.group() if r.random()<.5 else 'loan_read(dm) { |s| let rr = ref_from_ptr(read, '+m.group(1)+', s); read(rr@k) }',src)
def chk(b,p):
    x=subprocess.run([b,'--check',p],capture_output=True,text=True); return x.returncode,(x.stderr.split('[')+['',''])[1].split(']')[0]
MAIN='#include <stdint.h>\n#include <stdbool.h>\nextern uint8_t go(bool,bool);\nint main(void){for(int i=0;i<4;++i)(void)go(i&1,i>>1);return 0;}\n'
def one(a):
    bins,seed,d=a; p=f'{d}/{seed}.nl'; open(p,'w').write(make(seed))
    v=[chk(b,p) for b in bins]; bad=''
    for k in (1,2):
        if v[k][0]==0 and (v[0][0]!=0 or seed%20==0):
            o=f'{d}/{seed}-{k}'; c=o+'.c'
            e=subprocess.run([bins[1],'--emit-c-library',o,p],capture_output=True,text=True)
            if e.returncode: 
                if k==1: bad+=f' noC({e.stderr[:120]})'
                break
            open(c,'a').write(MAIN.replace('extern uint8_t go(bool,bool);\n',''))
            g=subprocess.run(['gcc-14','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-o',c[:-2],c],capture_output=True,text=True)
            if g.returncode: bad+=' gcc '+g.stderr[:200]; break
            x=subprocess.run([c[:-2]],capture_output=True,text=True)
            if x.returncode: bad+=f' RUNBAD{k} '+x.stderr[:200].replace('\n',' ')
            [os.remove(q) for q in (c,o,o+'.h')]; break
    if not bad: os.remove(p)
    return seed,v,bad
def main():
    bins=sys.argv[1:4]; s,n=int(sys.argv[4]),int(sys.argv[5]); d=tempfile.mkdtemp(prefix='ways')
    cnt=collections.Counter(); lost=[]
    with ThreadPoolExecutor(4) as ex:
        for seed,v,bad in ex.map(one,((bins,i,d) for i in range(s,s+n))):
            cnt['old' if v[0][0]==0 else 'old refuses','new' if v[1][0]==0 else 'new refuses','bare' if v[2][0]==0 else 'bare refuses']+=1
            if v[2][0]==0 and v[1][0]!=0: cnt['bare only']+=1; print('BAREONLY',seed,v) if cnt['bare only']<5 else 0
            if v[0][0]==0 and v[1][0]: lost.append((seed,v[1][1]))
            if bad: print('BAD',seed,bad,d)
    for k,c in cnt.items(): print(c,k)
    print('lost',lost[:10],len(lost))

if __name__=='__main__': main()
