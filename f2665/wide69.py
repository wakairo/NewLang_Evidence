"""PR 2669 の最後の1回：Tの表の軸の外。持ち主を、腕の入れ子、くり返し、確保の腕、関数の切り出し、別々の部品、作り直しで、乱数で組む。
同じプログラムを、途中の式を関数へ切り出した版と対にし、合否が同じかも見る。python3 wide69.py 種 本数 基準 候補…"""
import sys,random,collections,hashlib
from concurrent.futures import ThreadPoolExecutor
import run
from chosen import OWN,COMMON
CM='Claim { root: %s, room: %s, rule: %s }'
class G:
    def __init__(s,seed,out): s.r=random.Random(seed); s.q=random.Random(seed+10**9); s.out=out; s.n=0; s.fn=[]; s.bad=False; s.cut=0; s.calls=0
    def v(s,p): s.n+=1; return f'{p}{s.n}'
    def cond(s): return s.r.choice(['c','c','d','d','c','true','false','pick(c, d)'])
    def claim(s,x,kind):  # Claim の中身を変える。戻り値（文、名前）
        r=s.r; k=r.random(); a,b,e,f=s.v('ro'),s.v('rm'),s.v('ru'),None
        op=f'let Claim {{ root: {a}, room: {b}, rule: {e} }} = {x}; '; y=s.v('z')
        if k<.35: return '',x
        if k<.45: return f'let {y} = relay({x}); ',y
        if k<.55: return op+f'let {y} = {CM%(a,b,e)}; ',y
        val=r.choice([1,2,3,3,1,200])
        if k<.7: return op+f'loan_read({e}) {{ |s| let w = ref_from_ptr(write, {a}, s); store(w@seal, u8({val})) }}; let {y} = {CM%(a,b,e)}; ',y
        if k<.78: return op+f'let {y} = build({a}, {b}, {e}); ',y
        if k<.88: m=s.v('n'); return op+f'let e{m} = loan_exclusive_read({e}) {{ |w| destroy({a}, w) }}; let {m} = loan_read({e}) {{ |s| initialize(e{m}, Letter {{ seal: u8({val}) }}, s) }}; let {y} = {CM%(m,b,e)}; ',y
        if k<.95: m=s.v('n'); return op+f'let e{m} = loan_exclusive_read({e}) {{ |w| destroy({a}, w) }}; let w{m} = erase_slot<Letter>(e{m}); finalize_domain({e}); let f{m} = lifetime_domain(); let i{m} = into_slot<Letter>(w{m}); let {m} = loan_read(f{m}) {{ |s| initialize(i{m}, Letter {{ seal: u8({val}) }}, s) }}; let {y} = {CM%(m,b,"f"+m)}; ',y
        if k<.975: # 写しを取って変えた後に読む
            h=s.v('h'); m=s.v('n'); s.bad=True; return op+f'let {h} = {a}; let e{m} = loan_exclusive_read({e}) {{ |w| destroy({a}, w) }}; let {m} = loan_read({e}) {{ |s| initialize(e{m}, Letter {{ seal: u8(1) }}, s) }}; let x{m} = loan_read({e}) {{ |s| let w = ref_from_ptr(read, {h}, s); read(w@seal) }}; let {y} = {CM%(m,b,e)}; ',y
        h=s.v('h'); return op+f'let {h} = {a}; let x{h} = loan_read({e}) {{ |s| let w = ref_from_ptr(read, {h}, s); read(w@seal) }}; let {y} = {CM%(a,b,e)}; ',y
    def end(s,S):
        o=''
        for x,k in S:
            if s.r.random()<.012: s.leak=True; s.bad=True; continue
            o+=f'let {s.v("o")} = {"shut" if k=="K" else "close"}({x}); '
        return o
    def E(s,S,ret,d,top=False):
        """S の全部を使い、ret（'C'＝Cabinet、'K'＝Claim、'U'＝u8）を返すブロックの中身"""
        r=s.r; S=list(S); r.shuffle(S); ks=[x for x in S if x[1]=='K']; cs=[x for x in S if x[1]=='C']
        t=s.E1(S,ret,d,r,ks,cs)
        # 切り出し。両方の版で、乱数の進み方を同じにする
        if s.q.random()<.25 and not top and d>0 and len(S)<=3:
            s.cut+=1
            if s.out:
                f=f'cut{s.cut}'; T={'K':'Claim','C':'Cabinet','U':'u8'}; ps=', '.join([f'{x}: {T[k]}' for x,k in S]+['c: bool','d: bool'])
                s.fn.append(f'fn {f}({ps}) -> {T[ret]} {{ {t} }}\n'); return f'{f}({", ".join([x for x,_ in S]+["c","d"])})'
        return t
    def E1(s,S,ret,d,r,ks,cs):
        k=r.random()
        if len(ks)>=2 and r.random()<.03: # 部品を入れ違える
            (a,_),(b,_)=ks[:2]; p=[s.v('p') for _ in range(6)]; x,y=s.v('z'),s.v('z'); w=r.random()<.5; s.bad=True
            pre=f'let Claim {{ root: {p[0]}, room: {p[1]}, rule: {p[2]} }} = {a}; let Claim {{ root: {p[3]}, room: {p[4]}, rule: {p[5]} }} = {b}; '
            pre+=(f'let {x} = {CM%(p[0],p[4],p[2])}; let {y} = {CM%(p[3],p[1],p[5])}; ' if w else f'let {x} = {CM%(p[0],p[1],p[5])}; let {y} = {CM%(p[3],p[4],p[2])}; ')
            return pre+s.E([q for q in S if q[0] not in(a,b)]+[(x,'K'),(y,'K')],ret,d-1)
        if d<=0 or k<.08: return s.leaf(S,ret,r,ks,cs)
        if k<.36: return f'if ({s.cond()}) {{ {s.E(S,ret,d-1)} }} else {{ {s.E(S,ret,d-1)} }}'
        if k<.58 and cs:
            x=r.choice(cs); R=[q for q in S if q!=x]; z=s.v('z'); return f'match {x[0]} {{ Vacant => {{ {s.E(R,ret,d-1)} }}, Sealed({z}) => {{ {s.E(R+[(z,"K")],ret,d-1)} }}, }}'
        if k<.80 and S:
            n=r.randint(1,min(2,len(S))); A=r.sample(S,n); R=[q for q in S if q not in A]; y=s.v('k'); ty='C' if ret!='K' or r.random()<.6 else 'K'
            if ty=='K' and not any(q[1]=='K' for q in A): ty='C'
            t=s.E(A,ty,d-1); return f'let {y} = {{ {t} }}; '+s.E(R+[(y,ty)],ret,d-1)
        if k<.90 and len(S)<3:
            z=s.v('z')
            if r.random()<.5: return f'match open(u8({r.choice([1,2,3])})) {{ Vacant => {{ {s.E(S,ret,d-1)} }}, Sealed({z}) => {{ {s.E(S+[(z,"K")],ret,d-1)} }}, }}'
            g=s.v('g'); return f'match try_allocate_one<Letter>() {{ None => {{ {s.E(S,ret,d-1)} }}, Some({g}) => {{ let OneBacking {{ allocation: m{g}, raw: w{g} }} = {g}; let p{g} = into_slot<Letter>(w{g}); let r{g} = lifetime_domain(); let q{g} = loan_read(r{g}) {{ |s| initialize(p{g}, Letter {{ seal: u8({r.choice([1,2,3,200])}) }}, s) }}; let {z} = {CM%("q"+g,"m"+g,"r"+g)}; {s.E(S+[(z,"K")],ret,d-1)} }}, }}'
        if k<.96 and cs and ret!='K':
            x=r.choice(cs); R=[q for q in S if q!=x]; y,i,w=s.v('k'),s.v('i'),s.v('l'); return f'let {y} = loop ({w} = {x[0]}, {i} = u8(0)) {{ if ({i} >= u8(2)) {{ break {w}; }} else {{ unit }}; let n{w} = {{ {s.E([(w,"C")],"C",d-1)} }}; continue(n{w}, {i} + u8(1)); }}; '+s.E(R+[(y,'C')],ret,d-1)
        return s.leaf(S,ret,r,ks,cs)
    def leaf(s,S,ret,r,ks,cs):
        if ret=='U':
            if S and r.random()<.5:
                x=r.choice(S); R=[q for q in S if q!=x]; o=s.v('o'); return s.end(R)+f'let {o} = {"shut" if x[1]=="K" else "close"}({x[0]}); '+(f'let t{o} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; loan_read(t{o}) {{ |q| read(element(array_span(q), usize({o}))) }}' if r.random()<.35 else o)
            return s.end(S)+'u8(1)'
        give=[q for q in S if ret=='C' or q[1]=='K']
        if ret=='K':
            if not give: # Claim が無い：作る
                if cs:
                    x=cs[0]; R=[q for q in S if q!=x]; return f'match {x[0]} {{ Vacant => {{ {s.end(R)}must() }}, Sealed(z{x[0]}) => {{ {s.end(R)}z{x[0]} }}, }}'
                return 'must()'
            x=r.choice(give); R=[q for q in S if q!=x]; a,y=s.claim(x[0],'K'); return (a+s.end(R) if r.random()<.5 else s.end(R)+a)+y
        if not give or r.random()<.3: return s.end(S)+'Cabinet::Vacant'
        x=r.choice(give); R=[q for q in S if q!=x]
        if x[1]=='C': return s.end(R)+x[0]
        a,y=s.claim(x[0],'K'); return (a+s.end(R) if r.random()<.5 else s.end(R)+a)+f'Cabinet::Sealed({y})'
def prog(seed,out):
    g=G(seed,out); d=g.r.choice([2,3,3,4,4,5]); n=g.r.choice([1,1,2]); S=[('a','K'),('b','K')][:n]
    b=g.E(S,'U',d,True)
    if n==2: b=f'match open(u8(3)) {{ Vacant => {{ shut(a) }}, Sealed(b) => {{ {b} }}, }}'
    t=OWN+COMMON+'fn pick(c: bool, d: bool) -> bool { if (c) { d } else { c } }\nfn build(r: ptr<Letter>, m: Allocation, l: LifetimeDomain) -> Claim { Claim { root: r, room: m, rule: l } }\n'+''.join(g.fn)+f'export(c) fn go(c: bool, d: bool) -> u8 {{ match open(u8(2)) {{ Vacant => {{ u8(0) }}, Sealed(a) => {{ {b} }}, }} }}\nfn main() -> unit {{ unit }}\n'
    return None if 'must()' in t else (t,g.bad,g.cut)
if __name__=='__main__':
    s0,N=int(sys.argv[1]),int(sys.argv[2]); ks=sys.argv[3:]; seen=set(); P=[]; s=s0*10**7
    while len(P)<N:
        s+=1; x=prog(s,False)
        if not x or len(x[0])>16000: continue
        h=hashlib.sha1(x[0].encode()).digest()
        if h in seen: continue
        seen.add(h); P.append((s,x[0],x[1],prog(s,True)[0] if x[2] else None))
    c=collections.Counter(); dg=collections.Counter(); ex=collections.defaultdict(list)
    def one(p):
        a=[run.run(k,p[1]) for k in ks]; return a,[run.run(k,p[3]) for k in ks[1:]] if p[3] else None
    with ThreadPoolExecutor(4) as pool:
        for p,(a,o) in zip(P,pool.map(one,P)):
            c['本']+=1; c['基準が受理']+=a[0][0]==0
            for i,(q,lb,g,r) in enumerate(a[1:]+(o or [])):
                w='切出し ' if i>=len(ks)-1 else ''
                c[w+'候補が受理']+=q==0
                if q==0 and p[2]: ex[w+'印が悪い物を受理 '+r[:30]].append(p[0])
                if r and r!='動いた': ex[w+'!!! '+r[:60]].append(p[0])
                if (q==0)!=(lb==0): ex[w+'検査とCの食い違い'].append(p[0])
                if q not in(0,3) or 'INTERNAL' in g: ex[w+'異常 '+g].append(p[0])
                if q: dg[g]+=1
                if not w and a[0][0]==0 and q: ex[('失う ' if a[0][1]==0 else '基準もCにならない ')+g].append(p[0])
                if not w and q and 'INTERNAL' in g and a[0][0]!=q: ex['新しい内部エラー'].append(p[0])
            if o and (a[1][0]==0)!=(o[0][0]==0): ex[f'切り出すと変わる {a[1][2]}→{o[0][2]}'].append(p[0])
    print(dict(c)); print(dg.most_common(14))
    for k,v in sorted(ex.items()): print('  ',k,len(v),v[:6])
