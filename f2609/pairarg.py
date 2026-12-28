"""使い回した答えが、usizeを2つ取る関数の引数にある形の乱数（#2609）。
python3 pairarg.py newlangc 本数 種 [基準]
同じ呼出しを何度も書いて答えを使い回させ、引数の1つ目、2つ目、3段に置く。Pythonでも計算し、引き算と割り算が壊れる入力があるのに通れば誤受理。
基準を渡すと、基準だけが通す物（後退）も数える。INTERNAL は内部の誤り"""
import sys,random,subprocess,tempfile,collections,pathlib
from concurrent.futures import ThreadPoolExecutor
K=[0,1,2,3,4,5,6,7,8,9,10,99,100,101,2**32,2**63,2**64-2,2**64-1]
F='''fn larger(a: usize, b: usize) -> usize { if (a > b) { return a; } else { unit }; return b; }
fn lesser(a: usize, b: usize) -> usize { if (a < b) { return a; } else { unit }; return b; }
fn left(a: usize, b: usize) -> usize { a }
fn right(a: usize, b: usize) -> usize { b }
fn gap(a: usize, b: usize) -> usize { if (a > b) { return a - b; } else { unit }; return usize(0); }
fn step(n: usize) -> usize { if (n > usize(100)) { return usize(1); } else { unit }; return usize(2); }
fn cap(n: usize) -> usize { if (n > usize(7)) { return usize(7); } else { unit }; return n; }
fn some(n: usize) -> usize { if (n > usize(3)) { return n; } else { unit }; return usize(3); }
fn put(a: ref<write,usize>, n: usize) -> usize { store(a, n); return n; }
'''
two={'larger':max,'lesser':min,'left':lambda a,b:a,'right':lambda a,b:b,'gap':lambda a,b:max(a-b,0)}
one={'step':lambda n:1 if n>100 else 2,'cap':lambda n:min(n,7),'some':lambda n:max(n,3)}
def tree(r,d):
    if d==0 or r.random()<.15:
        k=r.random()
        if k<.3: return r.choice(['n','m'])
        return (r.choice(list(one)),r.choice(['n','m']))
    return (r.choice(list(two)),tree(r,d-1),tree(r,r.randrange(d)))
def show(t): return t if isinstance(t,str) else f"{t[0]}({', '.join(map(show,t[1:]))})"
def val(t,e): return e[t] if isinstance(t,str) else (one[t[0]](val(t[1],e)) if t[0] in one else two[t[0]](val(t[1],e),val(t[2],e)))
def calls(t): return [] if isinstance(t,str) else [t]+[c for x in t[1:] for c in calls(x)]
def make(seed):
    r=random.Random(seed); t=tree(r,r.randint(1,3)); u=tree(r,r.randint(1,2)); pre=''; i=0
    for c in r.sample(calls(t)+calls(u),min(len(calls(t)+calls(u)),r.randint(0,3))): pre+=f'let v{i} = {show(c)}; '; i+=1
    if r.random()<.3: pre+=f'let z = {show(t)}; '
    k=r.choice([1,2,3,6,7,8]); op=r.choice(['sub','div','diff','add'])
    if op=='sub': use=f'usize({k}) - {show(t)}'; f=lambda e:val(t,e)<=k
    elif op=='div': use=f'usize({k}) / {show(t)}'; f=lambda e:val(t,e)!=0
    elif op=='add': use=f'{show(t)} + usize({k})'; f=lambda e:val(t,e)+k<2**64
    else: use=f'larger({show(u)}, {show(t)}) - {show(t)}' if r.random()<.5 else f'{show(t)} - lesser({show(t)}, {show(u)})' if r.random()<.5 else f'{show(u)} - {show(t)}'; f=None
    if f is None:
        if use.startswith('larger('): f=lambda e:True
        elif 'lesser(' in use and use==f'{show(t)} - lesser({show(t)}, {show(u)})': f=lambda e:True
        else: f=lambda e:val(u,e)>=val(t,e)
    bad=any(not f({'n':n,'m':m}) for n in K for m in K)
    head=r.choice(['export(c) fn probe(n: usize, m: usize) -> usize','fn probe(n: usize, m: usize) -> usize'])
    return bad,F+f'{head} {{ {pre}{use} }}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    k,count,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); base=sys.argv[4] if len(sys.argv)>4 else None
    d=tempfile.mkdtemp(); c=collections.Counter(); shown=0
    def run(s):
        bad,t=make(s); p=pathlib.Path(d)/f'{s}.nl'; p.write_text(t)
        o=[subprocess.run([x,'--check',str(p)],capture_output=True,text=True) for x in ([k,base] if base else [k])]; p.unlink(); return bad,t,o
    with ThreadPoolExecutor(3) as x:
        for bad,t,o in x.map(run,range(seed,seed+count)):
            ok=o[0].returncode==0; c['悪を断る' if bad and not ok else '!!! 誤受理' if bad else '良を受理' if ok else '良を断る']+=1
            if o[0].returncode not in(0,3): c[f'終了 {o[0].returncode}']+=1
            if 'INTERNAL]' in o[0].stderr: c['INTERNAL']+=1
            if base: c['基準だけ通す']+=o[1].returncode==0 and not ok; c['新しく通る']+=ok and o[1].returncode!=0
            if bad and ok and shown<3: shown+=1; print(t)
    print(dict(c))
