# Random choices between heap arrays. The model knows every length that can
# reach the last access, so it knows whether the access is always in range.
import random,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
new,seed,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); base=sys.argv[4] if len(sys.argv)>4 else None
R=random.Random(seed)
def gen():
    # symbolic lengths: constants, or the names p (k < p is known) and q
    pool=R.choice([['usize(8)','usize(6)','usize(4)'],['p'],['p','p','p','q'],['usize(8)','usize(3)','p']])
    def ln(): return R.choice(pool)
    names=iter('abcdefghijklmno'); body=[]; live=[]; made=[0]
    helper=[]
    def fail(ind): return ' '.join(f'release_heap({v});' for v in live)+' return u8(0);'
    def alloc(l):
        v=next(names)
        via=R.random()
        call=f'try_heap_array<u8>({l})' if via<.7 else f'make({l})'
        body.append(f'    let {v} = match {call} {{ Some(z) => {{ z }}, None => {{ {fail(0)} }} }};')
        live.append(v); return v
    L={}
    for _ in range(R.choice([2,2,3])):
        l=ln(); v=alloc(l); L[v]={l}
    while len(live)>1:
        a,b=R.sample(live,2); v=next(names); s=R.randrange(5)
        c=R.choice(['s','t','p > q'])
        if s==0:
            body.append(f'    let {v} = if ({c}) {{ release_heap({b}); {a} }} else {{ release_heap({a}); {b} }};'); r=L[a]|L[b]
        elif s==1:
            body.append(f'    let {v} = match o {{ None => {{ release_heap({b}); {a} }}, Some(z) => {{ release_heap({a}); {b} }} }};'); r=L[a]|L[b]
        elif s==2:
            l=ln()
            body.append(f'    release_heap({b});')
            body.append(f'    let {v} = match try_heap_array<u8>({l}) {{ None => {{ {a} }}, Some(z) => {{ release_heap({a}); z }} }};'); r=L[a]|{l}
        elif s==3:
            body.append(f'    let {v} = pick(s, {a}, {b});'); r=L[a]|L[b]
        else:
            body.append(f'    let {v} = if ({c}) {{ if (t) {{ release_heap({b}); {a} }} else {{ release_heap({a}); {b} }} }} else {{ release_heap({b}); {a} }};'); r=L[a]|L[b]
        live.remove(a);live.remove(b);live.append(v);L[v]=r
    v=live[0]; idx=R.choice(['k','k','k','usize(3)'] if 'p' in pool else ['usize(3)','usize(3)','usize(5)'])
    def ok(l):
        if idx=='k': return l=='p'
        i=int(idx[6:-1]); return l.startswith('usize') and int(l[6:-1])>i
    good=all(ok(l) for l in L[v])
    change=R.random()<.15   # p changes after the test of k: relations with old lengths hold only for arrays made before
    pre=['    if (k >= p) { return u8(0); } else { unit };']
    src='''fn make(n: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(n) { None => { Option<HeapArray<u8>>::None }, Some(v) => { Option<HeapArray<u8>>::Some(v) } }
}
fn pick(c: bool, a: HeapArray<u8>, b: HeapArray<u8>) -> HeapArray<u8> {
    if (c) { release_heap(b); return a; } else { unit };
    release_heap(a);
    b
}
fn work(s: bool, t: bool, o: Option<u8>, p: usize, q: usize, k: usize, x: u8) -> u8 {
'''+'\n'.join(pre+body)+f'''
    loan_write({v}) {{ |w| store(element(array_span(w), {idx}), x) }};
    release_heap({v});
    x
}}
fn main() -> unit {{ let a = work(true, false, Option<u8>::None, usize(5), usize(9), usize(4), u8(1)); let b = work(false, true, Option<u8>::Some(u8(2)), usize(7), usize(1), usize(0), u8(1)); }}
'''
    return src,good
def run(c):
    src,good=c
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(src);f.flush(); r=[]
        for b in [new,base]:
            if not b: continue
            p=subprocess.run([b,'--check',f.name],capture_output=True,text=True); r.append((p.returncode,(p.stderr or p.stdout).split(': error')[-1][:110]))
        if r[0][0]==0:
            e=subprocess.run([new,'--emit-c17-to',f.name+'.c',f.name],capture_output=True,text=True)
            import os
            if os.path.exists(f.name+'.c'): os.unlink(f.name+'.c')
            if e.returncode: r[0]=(98,'NOEMIT '+e.stderr[:200])
    return src,good,r
from collections import Counter
C=Counter(); shown=Counter()
with ThreadPoolExecutor(3) as ex:
    for src,good,r in ex.map(run,[gen() for _ in range(n)]):
        acc=r[0][0]==0; C['good' if good else 'bad','acc' if acc else 'ref']+=1
        if len(r)>1: C['base','good' if good else 'bad','acc' if r[1][0]==0 else 'ref']+=1; 
        if len(r)>1 and r[1][0]==0 and not acc: print('LOST',r,src)
        if not good and acc: print('UNSOUND',src)
        if r[0][0] not in (0,1,3) or (good and not acc):
            key=r[0][1][:70]; shown[key]+=1
            if shown[key]==1: print('MISS',r[0]); print(src)
print(C); print(shown)
