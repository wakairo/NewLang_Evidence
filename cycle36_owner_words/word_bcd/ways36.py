"""出口ごとに違う持ち主を返す関数の乱数（語C・D、#2596）。関数は2人の持ち主を受け取り、道ごとに、どちらかを返す、場所を作り直す、新しく確保する、無しを返す、くり返しで取り替える、を選ぶ。
途中で番号とlinkを替え、呼ぶ側は、返った物、前の `ptr`、番号、linkを使う。正解は、条件と確保の成否の全部の組を、小さなまねで動かして決める。
usage: ways36.py 種 本数 基準 候補 [本体なし…]    ways36.py show 種"""
import sys,random,subprocess,re,collections,itertools
from concurrent.futures import ThreadPoolExecutor
O='Option<ptr<N>>'
H=f'''struct N {{ k: u8, next: {O} }}
struct Own {{ r: ptr<N>, a: Allocation, d: LifetimeDomain }}
sum Maybe {{ No, Yes(Own), }}
sum Kind {{ Empty(u8), Full(Own), Cut(Own), }}
fn end(o: Own) -> unit {{ let Own {{ r, a, d }} = o; let e = loan_exclusive_read(d) {{ |w| destroy(r, w) }}; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }}
fn own(g: OneBacking, v: u8) -> Own {{ let OneBacking {{ allocation, raw }} = g; let d = lifetime_domain(); let s = into_slot<N>(raw); let p = loan_read(d) {{ |t| initialize(s, N {{ k: v, next: {O}::None }}, t) }}; Own {{ r: p, a: allocation, d: d }} }}
fn redo(o: Own, v: u8) -> Own {{ let Own {{ r, a, d }} = o; let e = loan_exclusive_read(d) {{ |w| destroy(r, w) }}; finalize_domain(d); let c = lifetime_domain(); let q = loan_read(c) {{ |t| initialize(e, N {{ k: v, next: {O}::None }}, t) }}; Own {{ r: q, a: a, d: c }} }}
fn setk(o: Own, v: u8) -> Own {{ let Own {{ r, a, d }} = o; loan_read(d) {{ |t| let w = ref_from_ptr(write, r, t); store(w@k, v) }}; Own {{ r: r, a: a, d: d }} }}
fn self(o: Own) -> Own {{ let Own {{ r, a, d }} = o; loan_read(d) {{ |t| let w = ref_from_ptr(write, r, t); store(w@next, {O}::Some(r)) }}; Own {{ r: r, a: a, d: d }} }}
fn cut(o: Own) -> Own {{ let Own {{ r, a, d }} = o; loan_read(d) {{ |t| let w = ref_from_ptr(write, r, t); store(w@next, {O}::None) }}; Own {{ r: r, a: a, d: d }} }}
'''
class Bad(Exception): pass
def gen(R):
    """道：(操作の列, 最後)。操作は x か y に。最後は x、y、新しい確保、無し"""
    ops=lambda: [(R.choice(['setk','redo','self','cut']),R.choice('xy'),R.choice([0,1,2,9])) for _ in range(R.choice([0,0,1,1,2]))]
    ret=R.choice(['Own','Own','Maybe','Maybe','Kind'])
    last=['x','y','x','y']+(['new'] if ret!='Own' else ['newx'])+(['no','no'] if ret!='Own' else [])
    ways=[(ops(),R.choice(last),R.choice(['Full','Cut']),R.choice([1,2,9])) for _ in range(R.choice([2,2,3]))]
    form=R.choice(['return','腕','loop'])
    use=[R.choice(['k','k','oldx','oldy','link','follow','twice','none']) for _ in range(R.choice([1,1,2]))]
    return ret,ways,form,use,R.choice([0,1]),R.choice([0,1,1]),(R.choice([1,9]),R.choice([1,9]))
def text(P):
    ret,ways,form,use,wrap,one,(kx,ky)=P; n=[0]
    full=lambda v,t: {'Own':v,'Maybe':f'Maybe::Yes({v})','Kind':f'Kind::{t}({v})'}[ret]
    nothing={'Own':None,'Maybe':'Maybe::No','Kind':'Kind::Empty(u8(3))'}[ret]
    def way(w,x='x',y='y'):
        ops,last,tag,v=w; s='let a0 = '+x+'; let b0 = '+y+'; '; a,b='a0','b0'
        for f,who,k in ops:
            n[0]+=1; z=f'{"a" if who=="x" else "b"}{n[0]}'; src=a if who=='x' else b
            s+=f'let {z} = {f}({src}{", u8(%d)"%k if f in("setk","redo") else ""}); '
            if who=='x': a=z
            else: b=z
        if last=='x': return s+f'end({b}); ',full(a,tag)
        if last=='y': return s+f'end({a}); ',full(b,tag)
        if last=='no': return s+f'end({a}); end({b}); ',nothing
        if last=='newx': return s+f'end({b}); let m = match try_allocate_one<N>() {{ None => {{ {a} }}, Some(g) => {{ end({a}); own(g, u8({v})) }}, }}; ','m'
        return s+f'end({a}); end({b}); let m = match try_allocate_one<N>() {{ None => {{ {nothing} }}, Some(g) => {{ {full(f"own(g, u8({v}))",tag)} }}, }}; ','m'
    cs=['c == u8(0)','c == u8(1)']
    if form=='loop':
        # 先の周の数だけ最初の操作を x に当て、その後で道を選ぶ
        ops=[o for o in ways[0][0] if o[1]=='x'][:1] or [('redo','x',ways[0][3])]
        f,_,k=ops[0]; pre=f'let x = loop (i = u8(0), z = x0) {{ if (i < c) {{ let w = {f}(z{", u8(%d)"%k if f in("setk","redo") else ""}); continue(i + u8(1), w); }} else {{ break z; }} }}; '
        body='c < u8(3)'; L=ways[-1]; a,b=way(L); F=f'fn f(x0: Own, y: Own, c: u8) -> {ret} {{ {pre}{a}{b} }}\n'
    elif form=='return':
        s=''
        for w,c in zip(ways[:-1],cs): a,b=way(w); s+=f'if ({c}) {{ {a}return {b}; }} else {{ unit }}; '
        a,b=way(ways[-1]); F=f'fn f(x: Own, y: Own, c: u8) -> {ret} {{ {s}{a}{b} }}\n'
    else:
        s=''
        for w,c in zip(ways[:-1],cs): a,b=way(w); s+=f'if ({c}) {{ {a}{b} }} else {{ '
        a,b=way(ways[-1]); F=f'fn f(x: Own, y: Own, c: u8) -> {ret} {{ {s}{a}{b}{" }"*(len(ways)-1)} }}\n'
    if wrap: F+=f'fn h(x: Own, y: Own, c: u8) -> {ret} {{ f(x, y, c) }}\n'
    u=''; done=False
    TAB='let t{0} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let z{0} = loan_read(t{0}) {{ |s| read(element(array_span(s), usize(v{0}))) }}; '
    for i,x in enumerate(use):
        if x=='k': u+=f'let v{i} = loan_read(d) {{ |t| let w = ref_from_ptr(read, r, t); read(w@k) }}; '+TAB.format(i)
        if x in('oldx','oldy'): u+=f'let v{i} = loan_read(d) {{ |t| let w = ref_from_ptr(read, p{x[3]}, t); read(w@k) }}; '
        if x=='link': u+=f'let l{i} = loan_read(d) {{ |t| let w = ref_from_ptr(read, r, t); read(w@next) }}; let v{i} = match l{i} {{ None => {{ u8(0) }}, Some(z) => {{ u8(9) }}, }}; '+TAB.format(i)
        if x=='follow': u+=f'let l{i} = loan_read(d) {{ |t| let w = ref_from_ptr(read, r, t); read(w@next) }}; let v{i} = match l{i} {{ None => {{ u8(0) }}, Some(z) => {{ loan_read(d) {{ |t| let w = ref_from_ptr(read, z, t); read(w@k) }} }}, }}; '+TAB.format(i)
    got=f'let Own {{ r, a, d }} = o; {u}end(Own {{ r: r, a: a, d: d }}); '+('end(x); ' if 'twice' in use else '')+'unit'
    call=('h' if wrap else 'f')+'(x, y, c)'
    M={'Own':f'let o = {call}; {got}','Maybe':f'match {call} {{ No => {{ unit }}, Yes(o) => {{ {got} }}, }}','Kind':f'match {call} {{ Empty(v) => {{ unit }}, Full(o) => {{ {got} }}, Cut(o) => {{ {got} }}, }}'}[ret]
    return H+F+f'''fn go(g: OneBacking, j: OneBacking, c: u8) -> unit {{ let x0 = own(g, u8({kx})); let y0 = own(j, u8({ky})); let Own {{ r: px, a: ax, d: dx }} = x0; let Own {{ r: py, a: ay, d: dy }} = y0; let x = Own {{ r: px, a: ax, d: dx }}; let y = Own {{ r: py, a: ay, d: dy }}; {M} }}
fn main() -> unit {{ match try_allocate_one<N>() {{ None => {{ unit }}, Some(g) => {{ match try_allocate_one<N>() {{ None => {{ let OneBacking {{ allocation, raw }} = g; deallocate(allocation, raw) }}, Some(j) => {{ {'go(g, j, u8(0))' if one else 'go(g, j, u8(0)); unit'} }}, }} }}, }} }}
'''
def truth(P):
    ret,ways,form,use,wrap,one,(kx,ky)=P
    for c,ok in itertools.product(range(4),(0,1)):
        W={}; idn=[0]
        def new(k): idn[0]+=1; W[idn[0]]=dict(k=k,l=None,live=True); return idn[0]
        x=px=new(kx); y=py=new(ky)
        def ap(f,o,k):
            if f=='setk': W[o]['k']=k; return o
            if f=='self': W[o]['l']=o; return o
            if f=='cut': W[o]['l']=None; return o
            W[o]['live']=False; return new(k)
        if form=='loop':
            f,_,k=([o for o in ways[0][0] if o[1]=='x'][:1] or [('redo','x',ways[0][3])])[0]
            for _ in range(c): x=ap(f,x,k)
            w=ways[-1]
        else: w=ways[min(c,len(ways)-1)]
        for f,who,k in w[0]:
            if who=='x': x=ap(f,x,k)
            else: y=ap(f,y,k)
        e=lambda o: W[o].update(live=False)
        last=w[1]
        if last=='x': e(y); o=x
        elif last=='y': e(x); o=y
        elif last=='no': o=None
        elif last=='newx':
            e(y)
            if ok: e(x); o=new(w[3])
            else: o=x
        else: o=new(w[3]) if ok else None
        if o is None: continue
        for u in use:
            if u=='k' and W[o]['k']>3: return False
            if u in('oldx','oldy') and o!=(px if u=='oldx' else py): return False # 別のDomainの根、または終わった根
            if u=='link' and W[o]['l']: return False
            if u=='follow' and W[o]['l'] and W[W[o]['l']]['k']>3: return False
            if u=='twice': return False
    return True
def run(b,t):
    p=subprocess.run([b,'--check','/dev/stdin'],input=t,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); return 'ok' if not p.returncode else m.group(1) if m else p.stderr[:90]
if __name__=='__main__':
    if sys.argv[1]=='show': P=gen(random.Random(int(sys.argv[2]))); print('//',truth(P),P); print(text(P)); sys.exit()
    s,n=int(sys.argv[1]),int(sys.argv[2]); B=sys.argv[3:]; C=collections.Counter(); ex=collections.defaultdict(list)
    def one(i): P=gen(random.Random(i)); t=text(P); return i,truth(P),[run(b,t) for b in B]
    with ThreadPoolExecutor(4) as e:
        for i,ok,r in e.map(one,range(s,s+n)):
            for j,a in enumerate(r):
                C['良' if ok else '悪',j,a]+=1
                if a=='ok' and not ok: ex['!!! 誤受理',j].append(i)
                if j and ok and a!='ok' and r[0]=='ok': ex['失う良',j,a].append(i)
                if j and ok and a=='ok' and r[0]!='ok': ex['新しい良',j].append(i)
                if j==2 and a=='ok' and r[1]!='ok': ex['*** 本体なしだけ受理'].append(i)
    for k,v in sorted(C.items(),key=str): print(*k,v)
    for k,v in ex.items(): print(k,len(v),v[:5])
