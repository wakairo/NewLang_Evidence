"""持ち主の入った直和を受け取る関数の乱数（#2596）。受け取った変種ごとに、番号やlinkを替える、作り直す、終える、別の変種や別の直和に入れて返す、新しく確保する、を選ぶ。
呼ぶ側は、変種が分かっている直和か、`if` で選んだ直和を渡し、返った物、前の `ptr`、番号、linkを使う。正解は、全部の入力を小さなまねで動かして決める。
usage: sumin36.py 種 本数 基準 候補 [本体なし…]    sumin36.py show 種"""
import sys,os,random,itertools,collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../stack')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ways36 import H,run
VAR={'Maybe':['No','Yes'],'Kind':['Empty','Full','Cut'],'Own':['own']}
HAS=lambda v: v in('Yes','Full','Cut','own')
def gen(R):
    t1=R.choice(['Maybe','Maybe','Kind']); t2=R.choice(['Own','Maybe','Kind','Own']); ret=R.choice(['Maybe','Maybe','Kind','u8','u8'])
    def way(av):
        ops=[(R.choice(['setk','redo','self','cut']),R.choice(av),R.choice([0,1,2,9])) for _ in range(R.choice([0,0,1,1,2]))] if av else []
        last=R.choice((av*2+['no']+['new'] if ret!='u8' else ['num','num']+['read '+a for a in av])) 
        return ops,last,R.choice(['Full','Cut']),R.choice([1,2,3,9])
    leaf={}
    for a in VAR[t1]:
        for b in VAR[t2]:
            av=(['x'] if HAS(a) else [])+(['y'] if HAS(b) else [])
            leaf[a,b]=[way(av) for _ in range(R.choice([1,1,2]))]
    def give(t,who):
        if t=='Own': return ['own']
        vs=VAR[t]; return [R.choice(vs[1:])] if R.random()<.45 else [vs[0]] if R.random()<.2 else R.sample(vs,2)
    use=[R.choice(['k','k','oldx','oldy','link','follow','twice','none']) for _ in range(R.choice([1,1,2]))]
    return t1,t2,ret,leaf,(give(t1,'x'),give(t2,'y')),use,R.choice([0,1]),(R.choice([1,9]),R.choice([1,9])),R.choice(['return','腕'])
def pack(t,v,o): return o if t=='Own' else f'{t}::{v}'+(f'({o})' if HAS(v) else '(u8(3))' if v=='Empty' else '')
TAB='let t{0} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let z{0} = loan_read(t{0}) {{ |s| read(element(array_span(s), usize(v{0}))) }}; '
def text(P):
    t1,t2,ret,leaf,(g1,g2),use,wrap,(kx,ky),form=P; n=[0]
    def way(w,av):
        ops,last,tag,v=w; s=''; cur={'x':'x','y':'y'}
        for f,who,k in ops:
            n[0]+=1; z=f'{who}{n[0]}'; s+=f'let {z} = {f}({cur[who]}{", u8(%d)"%k if f in("setk","redo") else ""}); '; cur[who]=z
        def end(keep=None): return ''.join(f'end({cur[a]}); ' for a in av if a!=keep)
        full=lambda o: pack(ret,'Yes' if ret=='Maybe' else tag,o); none={'Maybe':'Maybe::No','Kind':'Kind::Empty(u8(3))'}.get(ret)
        if last=='num': return s+end(),f'u8({v})'
        if last[:4]=='read':
            a=last[5]; n[0]+=1; i=n[0]; return s+f'let Own {{ r: r{i}, a: a{i}, d: d{i} }} = {cur[a]}; let k{i} = loan_read(d{i}) {{ |t| let w = ref_from_ptr(read, r{i}, t); read(w@k) }}; end(Own {{ r: r{i}, a: a{i}, d: d{i} }}); '+end(a),f'k{i}'
        if last=='no': return s+end(),none
        if last=='new': return s+end()+f'let m = match try_allocate_one<N>() {{ None => {{ {none} }}, Some(g) => {{ {full(f"own(g, u8({v}))")} }}, }}; ','m'
        return s+end(last),full(cur[last])
    def arms(a,b):
        av=(['x'] if HAS(a) else [])+(['y'] if HAS(b) else []); L=leaf[a,b]
        if len(L)==1: s,e=way(L[0],av); return s+e
        (s,e),(u,g)=way(L[0],av),way(L[1],av)
        return f'if (c == u8(0)) {{ {s}return {e}; }} else {{ unit }}; {u}{g}' if form=='return' else f'if (c == u8(0)) {{ {s}{e} }} else {{ {u}{g} }}'
    bind=lambda v,o: f'{v}({o})' if HAS(v) else 'Empty(_)' if v=='Empty' else v
    def second(a): return arms(a,'own') if t2=='Own' else 'match n { '+' '.join(f'{bind(b,"y")} => {{ {arms(a,b)} }},' for b in VAR[t2])+' }'
    p2='y' if t2=='Own' else 'n'
    F=f'fn f(m: {t1}, {p2}: {t2}, c: u8) -> {ret} {{ match m {{ '+' '.join(f'{bind(a,"x")} => {{ {second(a)} }},' for a in VAR[t1])+' } }\n'
    if wrap: F+=f'fn h(m: {t1}, {p2}: {t2}, c: u8) -> {ret} {{ f(m, {p2}, c) }}\n'
    def make(t,g,o,name,c):
        one=lambda v: (pack(t,v,o) if HAS(v) else f'end({o}); '+pack(t,v,o))
        return f'let {name} = {{ {one(g[0])} }}; ' if len(g)==1 else f'let {name} = if (b == u8({c})) {{ {one(g[0])} }} else {{ {one(g[1])} }}; '
    u=''
    for i,x in enumerate(use):
        if x=='k': u+=f'let v{i} = loan_read(d) {{ |t| let w = ref_from_ptr(read, r, t); read(w@k) }}; '+TAB.format(i)
        if x in('oldx','oldy'): u+=f'let v{i} = loan_read(d) {{ |t| let w = ref_from_ptr(read, p{x[3]}, t); read(w@k) }}; '
        if x=='link': u+=f'let l{i} = loan_read(d) {{ |t| let w = ref_from_ptr(read, r, t); read(w@next) }}; let v{i} = match l{i} {{ None => {{ u8(0) }}, Some(z) => {{ u8(9) }}, }}; '+TAB.format(i)
        if x=='follow': u+=f'let l{i} = loan_read(d) {{ |t| let w = ref_from_ptr(read, r, t); read(w@next) }}; let v{i} = match l{i} {{ None => {{ u8(0) }}, Some(z) => {{ loan_read(d) {{ |t| let w = ref_from_ptr(read, z, t); read(w@k) }} }}, }}; '+TAB.format(i)
    got=f'let Own {{ r, a, d }} = o; {u}end(Own {{ r: r, a: a, d: d }}); '+('end(Own { r: px, a: ax, d: dx }); ' if 'twice' in use else '')+'unit'
    call=f'{"h" if wrap else "f"}(m, n, c)'
    if ret=='u8': M=f'let v0 = {call}; '+(TAB.format(0) if 'k' in use else '')+('end(Own { r: px, a: ax, d: dx }); ' if 'twice' in use else '')+'unit'
    else: M=f'match {call} {{ '+' '.join(f'{bind(v,"o")} => {{ {got if HAS(v) else "unit"} }},' for v in VAR[ret])+' }'
    return H+F+f'''fn go(g: OneBacking, j: OneBacking, b: u8, c: u8) -> unit {{ let x0 = own(g, u8({kx})); let y0 = own(j, u8({ky})); let Own {{ r: px, a: ax, d: dx }} = x0; let Own {{ r: py, a: ay, d: dy }} = y0; let x = Own {{ r: px, a: ax, d: dx }}; let y = Own {{ r: py, a: ay, d: dy }}; {make(t1,g1,'x','m',0)}{make(t2,g2,'y','n',1)}{M} }}
fn main() -> unit {{ match try_allocate_one<N>() {{ None => {{ unit }}, Some(g) => {{ match try_allocate_one<N>() {{ None => {{ let OneBacking {{ allocation, raw }} = g; deallocate(allocation, raw) }}, Some(j) => {{ go(g, j, u8(0), u8(1)) }}, }} }}, }} }}
'''
def truth(P):
    t1,t2,ret,leaf,(g1,g2),use,wrap,(kx,ky),form=P
    if 'twice' in use: return False
    for b,c,ok in itertools.product((0,1,2),(0,1),(0,1)):
        W={}
        def new(k): W[len(W)+1]=dict(k=k,l=None); return len(W)
        px,py=new(kx),new(ky); cur={'x':px,'y':py}
        v1=g1[0] if len(g1)==1 or b==0 else g1[1]; v2=g2[0] if len(g2)==1 or b==1 else g2[1]
        L=leaf[v1,v2]; ops,last,tag,v=L[0] if len(L)==1 or c==0 else L[1]
        for f,who,k in ops:
            o=cur[who]
            if f=='setk': W[o]['k']=k
            elif f=='self': W[o]['l']=o
            elif f=='cut': W[o]['l']=None
            else: cur[who]=new(k)
        if ret=='u8':
            if 'k' in use and (v if last=='num' else W[cur[last[5]]]['k'])>3: return False
            continue
        o=cur[last] if last in cur else new(v) if last=='new' and ok else None
        if o is None: continue
        for u in use:
            if u=='k' and W[o]['k']>3 or u in('oldx','oldy') and o!=(px if u=='oldx' else py) or u=='link' and W[o]['l'] or u=='follow' and W[o]['l'] and W[W[o]['l']]['k']>3: return False
    return True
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
