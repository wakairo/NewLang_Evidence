"""relies.py COMPILERS SEED COUNT [--keep DIR]: is every breach of an author's promise in the record? (PR 2622, #2557; the ruling, condition 3)
`unchecked ref_from_ptr(read, p, l)` stands in a function that receives p, straight or in a loop that follows `next`, below 0 to 4 levels of other functions;
some receive the ptr, some a ref to a node that holds it, some a number that picks it. Two nodes live under one domain, a third under another one. The program
hands over a node of the right domain (right), or for some n the third node (a breach: the target does not belong to the domain of the loan), or for some n a node that has ended (dead).
What must hold, by construction and not from a compiler:
 a breach that is accepted has in the first lines of the C the promise by line and column, and every call on the way to it;  MISSING otherwise
 a right program that is accepted gives the right value under ASan and UBSan.
COMPILERS with commas: for each program all must agree on exit, first diagnostic and every line of the record."""
import sys,re,random,subprocess,tempfile,pathlib,collections
from concurrent.futures import ThreadPoolExecutor
N='struct Node { next: Option<ptr<Node>>, payload: u8 }\n'; L='l: ref<read,LifetimeDomain>'; NONE='Option<ptr<Node>>::None'
def make(seed):
    r=random.Random(seed); kind=r.choice(('right','breach','breach','dead')); T=[N]; way=[]; M=lambda k:f'@{k}@'   # @k@ marks a position of the way
    k=0
    for i in range(r.choice((0,0,3,30))):
        T.append(f'fn fill{i}(x: usize) -> usize {{\n    let a = x % usize({i+2});\n    let b = if (a > usize(3)) {{ a - usize(3) }} else {{ a }};\n    b + {"usize(1)" if not i else f"fill{i-1}(b)"} % usize(9)\n}}\n')
    fill=len(T)-1; leaf=r.choice(('straight','loop','branch'))
    if leaf=='straight': T.append(f'fn f0(p: ptr<Node>, {L}, n: usize) -> u8 {{\n    let r = @0@unchecked ref_from_ptr(read, p, l);\n    read(r@payload)\n}}\n')
    elif leaf=='branch': T.append(f'fn f0(p: ptr<Node>, {L}, n: usize) -> u8 {{\n    if (n > usize(100)) {{ return u8(3); }} else {{ unit }};\n    let r = @0@unchecked ref_from_ptr(read, p, l);\n    if (read(r@payload) > u8(200)) {{ u8(1) }} else {{ read(r@payload) }}\n}}\n')
    else: T.append(f'fn f0(p: ptr<Node>, {L}, n: usize) -> u8 {{\n    loop (q = p, i = usize(0)) {{\n        let r = @0@unchecked ref_from_ptr(read, q, l);\n        if (i >= usize(1)) {{ break read(r@payload); }} else {{ unit }};\n        match read(r@next) {{ None => {{ break read(r@payload); }}, Some(t) => {{ continue(t, i + usize(1)); }}, }}\n    }}\n}}\n')
    k=1; top='p'
    for i in range(1,r.choice((1,2,2,3,4,5))):
        big=f'    let z = fill{fill-1}(n);\n' if fill and r.random()<.5 else ''
        if top=='p' and r.random()<.45 and leaf!='loop': T.append(f'fn f{i}(x: ref<read,Node>, {L}, n: usize) -> u8 {{\n{big}    match read(x@next) {{ None => {{ u8(0) }}, Some(p) => {{ @{k}@f{i-1}(p, l, n) }}, }}\n}}\n'); top='x'
        elif top=='p': T.append(f'fn f{i}(p: ptr<Node>, {L}, n: usize) -> u8 {{\n{big}    let v = @{k}@f{i-1}(p, l, n);\n    v\n}}\n')
        else: T.append(f'fn f{i}(x: ref<read,Node>, {L}, n: usize) -> u8 {{\n{big}    @{k}@f{i-1}(x, l, n)\n}}\n')
        k+=1
    f=f'f{k-1}'; bad={'right':'b','breach':'c','dead':'d'}[kind]; K=r.choice((1,2,3))
    pick=f'let p = if (n < usize({K})) {{ a }} else {{ {bad} }};' if r.random()<.7 or kind=='right' else f'let p = {bad};'
    node=lambda v,life,val,body,nx=NONE: f'''match try_allocate_one<Node>() {{ None => {{ CLOSE usize(99) }}, Some(g{v}) => {{
    let OneBacking {{ allocation: o{v}, raw: w{v} }} = g{v}; let s{v} = into_slot<Node>(w{v});
    let {v} = loan_read({life}) {{ |s| initialize(s{v}, Node {{ next: {nx}, payload: u8({val}) }}, s) }};
    {body} }}, }}'''
    end=lambda v,life:f'let e{v} = loan_exclusive_read({life}) {{ |x| destroy({v}, x) }}; let h{v} = erase_slot<Node>(e{v}); deallocate(o{v}, h{v});'
    use=f'{pick}\n'
    if top=='p': use+=f'    let v = loan_read(al) {{ |s| @{k}@{f}(p, s, n) }};\n'
    else: use+=f'    let old = loan_read(cl) {{ |t| let m = ref_from_ptr(write, c, t); replace(m@next, Option<ptr<Node>>::Some(p)) }};\n    let v = loan_read(cl) {{ |t| loan_read(al) {{ |s| let m = ref_from_ptr(read, c, t); @{k}@{f}(m, s, n) }} }};\n'
    k+=1
    def nest(o):   # each allocation that fails closes what is open
        if not o: return use_all
        v,life,val=o[0]; return node(v,life,val,nest(o[1:]))
    order=[('a','al',7),('b','al',8),('c','cl',9)]+([('d','al',10)] if kind=='dead' else [])
    use_all=(end('d','al')+'\n    ' if kind=='dead' else '')+use+'    '+' '.join(end(v,l) for v,l,_ in order[:3])+'\n    usize(v)'
    b=nest(order)
    for i in range(len(order)): b=b.replace('CLOSE',' '.join(end(v,l) for v,l,_ in order[:i]),1)
    T.append(f'fn work(n: usize) -> usize {{\n    let al = lifetime_domain(); let cl = lifetime_domain();\n    let out = {b};\n    finalize_domain(al); finalize_domain(cl);\n    out\n}}\n')
    main=r.random()<.35; T.append(f'fn main() -> unit {{ let x = @{k}@work(usize({K})); assert(x == usize(8)); unit }}\n' if main else f'export(c) fn go(n: usize) -> usize {{ @{k}@work(n) }}\n')
    t=''.join(T); pos={}
    while (m:=re.search(r'@(\d+)@',t)): pos[int(m[1])]=(t.count('\n',0,m.start())+1,m.start()-t.rfind('\n',0,m.start())); t=t[:m.start()]+t[m.end():]
    return t,kind,pos,main,K,leaf,top
def one(j):
    B,seed=j; t,kind,pos,main,K,leaf,top=make(seed); R=[]
    for c in B:
        with tempfile.TemporaryDirectory() as d:
            d=pathlib.Path(d); (d/'a.nl').write_text(t); q=subprocess.run([c,*(['--emit-c17-to','lib.c'] if main else ['--emit-c-library','lib']),'a.nl'],cwd=d,capture_output=True,text=True)
            if q.returncode: R.append((q.returncode,'\n'.join(q.stderr.split('\n')[:1]),[],'')); continue
            s=(d/'lib.c').read_text(); rec=re.findall(r'/\* unchecked .*?\*/',s); run=''
            if kind=='right':
                if not main: (d/'m.c').write_text('#include <stddef.h>\nsize_t go(size_t);\nint main(void){for(size_t i=0;i<5;++i){size_t w=i<%d?7:8;if(go(i)!=w)return 9;}return 0;}'%K)
                g=subprocess.run(['gcc','-std=gnu17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','lib.c',*([] if main else ['m.c']),'-o','m'],cwd=d,capture_output=True,text=True); run='gcc '+g.stderr[:200] if g.returncode else ''
                if not run: g=subprocess.run(['./m'],cwd=d,capture_output=True,text=True); run='right' if not g.returncode else f'WRONG {g.returncode} {g.stderr[:200]}'
            R.append((0,'',rec,run))
    return seed,t,kind,pos,leaf,top,R
def main():
    v=sys.argv[1:]; keep=None
    if '--keep' in v: i=v.index('--keep'); keep=pathlib.Path(v[i+1]); keep.mkdir(parents=True,exist_ok=True); del v[i:i+2]
    B=v[0].split(','); C=[collections.Counter() for _ in B]; codes=collections.Counter(); bad=0
    with ThreadPoolExecutor(3) as x:
        for seed,t,kind,pos,leaf,top,R in x.map(one,[(B,int(v[1])*1000000+i) for i in range(int(v[2]))]):
            why=[]
            for c,(e,diag,rec,run) in zip(C,R):
                c[kind,'refused' if e else 'accepted']+=1
                if e: codes[kind,leaf,top,(re.search(r'\[([\w-]+)\]',diag) or [0,diag])[1]]+=1; continue
                if kind=='right':
                    c[run.split()[0]]+=1
                    if run!='right': why.append(run)
                else:
                    want=['%d:%d: the author'%pos[0]]+['the call at %d:%d '%pos[i] for i in range(1,len(pos))]; miss=[w for w in want if not any(w in l for l in rec)]
                    c['MISSING']+=bool(miss)
                    if miss: why.append(('MISSING',miss))
            if any(x[:3]!=R[0][:3] for x in R): why.append('THE COMPILERS DIFFER')
            if why:
                bad+=1
                if bad<6: print(seed,kind,leaf,top,why)
                if keep: (keep/f'{seed}.nl').write_text(t)
    for b,c in zip(B,C): print(pathlib.Path(b).name,dict(c))
    print('refused:',dict(codes)); print('programs with something wrong:',bad)
if __name__=='__main__': main()
