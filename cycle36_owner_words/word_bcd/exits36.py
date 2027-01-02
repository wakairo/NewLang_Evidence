"""語B：出口が2つある関数が、根を1つ作って返す。make36.py の2つの持ち主の形は、出口が2つだと基準も断るので、持ち主1つで見る。
usage: exits36.py 種 本数 基準 候補 [本体なし…]     exits36.py show 種"""
import make36
from make36 import *
OW='struct Own { r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8 }\n'
def gen(seed):
    R=random.Random(seed); ch=R.choice; src=ch(['g','o同じDomain','o新しいDomain']); v=ch([0,3,9]); wv=ch([2,9])
    shape=ch(['early','early2','match','loop','arms','straight']); U=[0]
    def way():
        U[0]+=1; i=U[0]; k=ch(['u8(1)','u8(9)','v','w','m']); n=ch(['u8(1)','u8(9)','v','m']); post=ch(['']*4+['k9','kw','self','remake','ro','keep'])
        if src=='g': post='' if post=='keep' else post; o=f'let OneBacking {{ allocation: a{i}, raw: x{i} }} = g; let d{i} = lifetime_domain(); let s{i} = into_slot<N>(x{i}); '
        else:
            o=f'let Own {{ r: r{i}, a: a{i}, d: d{i}, n: n{i} }} = o; '
            if post=='keep': return o+'#'+f'Own {{ r: r{i}, a: a{i}, d: d{i}, n: {n} }}',dict(k='old',n=n,link=None,ro=False)
            o+=f'let s{i} = loan_exclusive_read(d{i}) {{ |z| destroy(r{i}, z) }}; '
            if src[-3:]!='同じD' and '新しい' in src: o+=f'finalize_domain(d{i}); let e{i} = lifetime_domain(); '
        d=f'e{i}' if '新しい' in src else f'd{i}'; ini=lambda p,s,k:f'let {p} = loan_read({d}) {{ |t| initialize({s}, N {{ k: {k}, next: {OP}::None }}, t) }}; '
        wr=lambda t_:f'loan_read({d}) {{ |t| let y{i} = ref_from_ptr(write, p{i}, t); store(y{i}@{t_}) }}; '
        o+=ini(f'p{i}',f's{i}',k); P=f'p{i}'; w=dict(k=k,n=n,link=None,ro=False)
        if post=='k9': o+=wr('k, u8(9)'); w['k']='u8(9)'
        if post=='kw': o+=wr('k, w'); w['k']='w'
        if post=='self': o+=wr(f'next, {OP}::Some(p{i})'); w['link']='self'
        if post=='remake': o+=f'let z{i} = loan_exclusive_read({d}) {{ |z| destroy(p{i}, z) }}; '+ini(f'q{i}',f'z{i}','u8(2)'); P=f'q{i}'; w['k']='u8(2)'
        if post=='ro': o+=f'let q{i} = loan_read({d}) {{ |t| let y{i} = ref_from_ptr(read, p{i}, t); ptr_from_ref(y{i}) }}; '; P=f'q{i}'; w['ro']=True
        return o+'#'+f'Own {{ r: {P}, a: a{i}, d: {d}, n: {n} }}',w
    (A,wa),(B,wb)=way(),way(); ret=lambda x:x.replace('#','return ')+';'; val=lambda x:x.replace('#','')
    M='let m = if (c) { v } else { w }; '; n9='if (v < u8(4)) { '
    body={'early':f'if (c) {{ {ret(A)} }} else {{ unit }}; {val(B)}','early2':f'if (c) {{ unit }} else {{ {ret(B)} }}; {val(A)}','arms':f'if (c) {{ {val(A)} }} else {{ {val(B)} }}',
      'match':f'let l = if (c) {{ Option<u8>::None }} else {{ Option<u8>::Some(v) }}; match l {{ None => {{ {ret(A)} }}, Some(u) => {{ unit }}, }}; {val(B)}',
      'loop':f'let j = loop (i = u8(0)) {{ if (i < u8(3)) {{ continue(i + u8(1)); }} else {{ break i; }} }}; if (c) {{ {ret(A)} }} else {{ unit }}; {val(B)}','straight':val(A)}[shape]
    par='g: OneBacking' if src=='g' else 'o: Own'
    F=f'fn f({par}, v: u8, w: u8, c: bool) -> Own {{ {M}{body} }}\n'
    if src!='g': F+=f'fn mk(g: OneBacking, v: u8) -> Own {{ let OneBacking {{ allocation, raw }} = g; let d = lifetime_domain(); let s = into_slot<N>(raw); let p = loan_read(d) {{ |t| initialize(s, N {{ k: v, next: {OP}::None }}, t) }}; Own {{ r: p, a: allocation, d: d, n: v }} }}\n'
    V=lambda e,c:{'v':v,'w':wv,'m':v if c else wv,'old':1}.get(e) if not e.startswith('u8') else int(e[3:-1])
    W=[]
    for c in(True,False):
        w=wa if c or shape=='straight' else wb; W.append(dict(k=V(w['k'],c),n=V(w['n'],c),link=w['link'],ro=w['ro'],keep=w['k']=='old'))
    ok=True; use=''; un=R.sample(['k','n','next','w','old'] if src!='g' else ['k','n','next','w'],ch([0,1,1,1,2]))
    for i,u in enumerate(un):
        op=lambda how,t,p='r':f'loan_read(d) {{ |t| let y{i} = ref_from_ptr({how}, {p}, t); {t} }}'
        if u=='n': use+=at('n',i); ok&=all(w['n']<4 for w in W)
        elif u=='k': use+=f'let k{i} = {op("read",f"read(y{i}@k)")}; '+at(f'k{i}',i); ok&=all(w['k']<4 for w in W)
        elif u=='w': use+=op('write',f'store(y{i}@k, u8(1))')+'; '; ok&=all(not w['ro'] for w in W); [w.update(k=1) for w in W]
        elif u=='old': use+=f'let k{i} = {op("read",f"read(y{i}@k)","r0")}; '; ok&=all(w['keep'] for w in W)
        else: use+=f'let l{i} = {op("read",f"read(y{i}@next)")}; let j{i} = match l{i} {{ None => {{ u8(1) }}, Some(u) => {{ u8(9) }}, }}; '+at(f'j{i}',i); ok&=all(w['link'] is None for w in W)
    pre='let o = f(g, vv, ww, c); ' if src=='g' else 'let Own { r: r0, a: a0, d: dd0, n: n0 } = mk(g, u8(1)); let o = f(Own { r: r0, a: a0, d: dd0, n: n0 }, vv, ww, c); '
    main=f'''fn use_it(g: OneBacking, c: bool) -> unit {{ let vv = u8({v}); let ww = u8({wv}); {pre}let Own {{ r, a, d, n }} = o; {use}let e = loan_exclusive_read(d) {{ |z| destroy(r, z) }}; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }}
fn main() -> unit {{ match try_allocate_one<N>() {{ None => {{ unit }}, Some(g) => {{ use_it(g, true) }}, }} }}
'''
    return ok,H+OW+F+main,(src,shape,tuple(un))
make36.gen=gen
if __name__=='__main__': sys.argv[0]='make36.py'; exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'make36.py')).read().split("if __name__=='__main__':")[1].replace('\n    ','\n').lstrip('\n'),'main','exec'))
