"""持ち主の要約の語（#2596 の2、語A〜D）より先に固定する総当たりの表。
「腕、くり返し、呼出しの中で知った事・替えた事が消えた後」（#2697 の軸）を、持ち主を返す・終える・選ぶ、と掛ける。
所 × 起きる事 × その後にもう一度する事 × 終わり方 × link の先の状態 × 呼ぶ側が見る物。正解は2つの条件の4通りをまねて動かして付ける。
usage: ownlost36.py [-nN（N本に1本）] 基準 [候補…]     ownlost36.py show 番号
候補の誤受理は `!!!`、基準（本体を開く版）が断って候補が通す悪い本も同じ。良い本を失えば「失う良」。BARE=1 で、最後の版を本体なしの版とみなし、`***`（基準が断り、本体なしだけが通す）を数える。"""
import sys,re,subprocess,collections,itertools,os
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
class Ret(Exception): pass
OP='Option<ptr<N>>'; S='s: ref<read,LifetimeDomain>'
H=f'''struct N {{ k: u8, next: {OP} }}
struct Own {{ r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8 }}
fn close(o: Own) -> unit {{ let Own {{ r, a, d, n }} = o; let e = loan_exclusive_read(d) {{ |w| destroy(r, w) }}; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }}
'''
U=[0]
def nx(): U[0]+=1; return U[0]
def ev(k,x):   # 持ち主を1人受けて、1人を出す式
    if k=='何もしない': return x
    i=nx(); o=f'let Own {{ r: r{i}, a: a{i}, d: d{i}, n: n{i} }} = {x}; '; P=lambda r=f'r{i}',d=f'd{i}',n=f'n{i}':f'Own {{ r: {r}, a: a{i}, d: {d}, n: {n} }}'
    w=lambda t:f'loan_read(d{i}) {{ |t{i}| let w{i} = ref_from_ptr(write, r{i}, t{i}); {t} }}; '
    fo=lambda t:f'let m{i} = loan_read(d{i}) {{ |t{i}| let w{i} = ref_from_ptr(read, r{i}, t{i}); read(w{i}@next) }}; match m{i} {{ None => {{ unit }}, Some(h{i}) => {{ {t} }}, }}; '
    en=f'let e{i} = loan_exclusive_read(d{i}) {{ |w| destroy(r{i}, w) }}; '; mk=lambda d:f'let q{i} = loan_read({d}) {{ |t{i}| initialize(e{i}, N {{ k: u8(3), next: {OP}::None }}, t{i}) }}; '
    return '{ '+o+{'中身を9に':w(f'store(w{i}@k, u8(9))')+P(),'中身を3に':w(f'store(w{i}@k, u8(3))')+P(),'番号を9に':P(n='u8(9)'),
     '作り直す':en+mk(f'd{i}')+P(r=f'q{i}'),'Domain も作り直す':en+f'finalize_domain(d{i}); let g{i} = lifetime_domain(); '+mk(f'g{i}')+P(r=f'q{i}',d=f'g{i}'),
     '読むだけにする':f'let q{i} = loan_read(d{i}) {{ |t{i}| let w{i} = ref_from_ptr(read, r{i}, t{i}); ptr_from_ref(w{i}) }}; '+P(r=f'q{i}'),
     'link を q へ':w(f'store(w{i}@next, {OP}::Some(q))')+P(),
     'link の先に9を書く':fo(f'let v{i} = ref_from_ptr(write, h{i}, s); store(v{i}@k, u8(9))')+P(),
     'link の先を読む':fo(f'let v{i} = ref_from_ptr(read, h{i}, s); let z{i} = read(v{i}@k); unit')+P(),
     'link の先の link を q へ':fo(f'let v{i} = ref_from_ptr(write, h{i}, s); store(v{i}@next, {OP}::Some(q))')+P()}[k]+' }'
EV=['中身を9に','番号を9に','作り直す','Domain も作り直す','読むだけにする','link を q へ','link の先に9を書く','link の先を読む','link の先の link を q へ']
AF=['何もしない','中身を3に','作り直す','link を q へ','link の先に9を書く','link の先を読む']
PL=['まっすぐ','if の腕','else の腕','2重の腕','両方の腕','くり返し','くり返しの腕','match の腕','替えてから早い return','残りが早い return','呼出しの中の腕']
FI=['x を返す','y を返す','選ぶ','両方終える']
ZS=['z','z は読むだけ','z は終わっている','None','None・q は y','None・q は x']
OB=['終えるだけ','結果の中身で番号','結果の番号で番号','結果に書く','前の x で読む','前の y で読む','結果の link の先で番号','z の中身で番号']
def text(c):
    pl,e1,af,fi,zs,ob=c; U[0]=0; T='u8' if fi=='両方終える' else 'Own'
    ret=lambda t:{'x を返す':f'close(y); return {t};','選ぶ':f'close(y); return {t};','y を返す':f'close({t}); return y;','両方終える':f'close({t}); close(y); return u8(1);'}[fi]
    E=lambda x:ev(e1,x); lp=lambda b:f'let x1 = loop (i = u8(0), h = x) {{ if (i < u8(2)) {{ let h2 = {b}; continue(i + u8(1), h2); }} else {{ break h; }} }}; '; G=''
    b={'まっすぐ':lambda:f'let x1 = {E("x")}; ','if の腕':lambda:f'let x1 = if (c) {{ {E("x")} }} else {{ x }}; ','else の腕':lambda:f'let x1 = if (c) {{ x }} else {{ {E("x")} }}; ',
     '2重の腕':lambda:f'let x1 = if (c) {{ if (e) {{ {E("x")} }} else {{ x }} }} else {{ x }}; ','両方の腕':lambda:f'let x1 = if (c) {{ {E("x")} }} else {{ {E("x")} }}; ',
     'くり返し':lambda:lp(E('h')),'くり返しの腕':lambda:lp(f'if (c) {{ {E("h")} }} else {{ h }}'),'match の腕':lambda:f'let x1 = match m {{ None => {{ x }}, Some(mm) => {{ {E("x")} }}, }}; ',
     '替えてから早い return':lambda:f'if (c) {{ let t = {E("x")}; {ret("t")} }} else {{ unit }}; let x1 = x; ','残りが早い return':lambda:f'let x1 = if (c) {{ {E("x")} }} else {{ {ret("x")} }}; ','呼出しの中の腕':lambda:'let x1 = ev(x, q, c, s); '}[pl]()
    if pl=='呼出しの中の腕': G=f'fn ev(x: Own, q: ptr<N>, c: bool, {S}) -> Own {{ if (c) {{ {E("x")} }} else {{ x }} }}\n'
    b+=f'let x2 = {ev(af,"x1")}; '+{'x を返す':'close(y); x2','y を返す':'close(x2); y','選ぶ':'if (e) { close(y); x2 } else { close(x2); y }','両方終える':'close(x2); close(y); u8(1)'}[fi]
    F=G+f'fn f(x: Own, y: Own, q: ptr<N>, m: Option<u8>, c: bool, e: bool, {S}) -> {T} {{ {b} }}\n'
    IX=lambda v:f'let t = Array<u8,4>{{u8(1),u8(2),u8(3),u8(4)}}; let v = loan_read(t) {{ |j| read(element(array_span(j), usize({v}))) }}; '
    def own(n,k,num,lk='None'): return f'let OneBacking {{ allocation: {n}a, raw: {n}w }} = g{n}; let {n}d = lifetime_domain(); let {n}i = into_slot<N>({n}w); let {n}p = loan_read({n}d) {{ |j| initialize({n}i, N {{ k: u8({k}), next: {OP}::{lk} }}, j) }}; '
    zend='let ze = loan_exclusive_read(zd) { |w| destroy(zp, w) }; deallocate(za, erase_slot<N>(ze)); '; dead=zs=='z は終わっている'
    zl='zl' if zs=='z は読むだけ' else 'zp'; Q={'None・q は y':'yp','None・q は x':'xp'}.get(zs,zl)
    main=own('z',1,0)+('let zl = loan_read(zd) { |j| let w = ref_from_ptr(read, zp, j); ptr_from_ref(w) }; ' if zl=='zl' else '')
    cl=lambda n:f'let {n}e = loan_exclusive_read({n}d) {{ |w| destroy({n}p, w) }}; deallocate({n}a, erase_slot<N>({n}e)); finalize_domain({n}d); '
    main+='match try_allocate_one<N>() { None => { '+zend+'finalize_domain(zd); u8(0) }, Some(gx) => { '+own('x',1,1,'None' if zs.startswith('None') else f'Some({zl})')+'match try_allocate_one<N>() { None => { '+cl('x')+zend+'finalize_domain(zd); u8(0) }, Some(gy) => { '+own('y',9,9)
    if dead: main+=zend
    main+=f'let m = if (c) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; let o = loan_read(zd) {{ |s| f(Own {{ r: xp, a: xa, d: xd, n: u8(1) }}, Own {{ r: yp, a: ya, d: yd, n: u8(9) }}, {Q}, m, c, e, s) }}; '
    rk=lambda p,d,f='k':f'loan_read({d}) {{ |j| let w = ref_from_ptr(read, {p}, j); read(w@{f}) }}'
    if fi!='両方終える':
        main+='let Own { r, a, d, n } = o; '; D='d'
        main+={'終えるだけ':'','結果の中身で番号':f'let u = {rk("r","d")}; '+IX('u'),'結果の番号で番号':IX('n'),'結果に書く':'loan_read(d) { |j| let w = ref_from_ptr(write, r, j); store(w@k, u8(1)) }; ',
         '前の x で読む':f'let u = {rk("xp","d")}; ','前の y で読む':f'let u = {rk("yp","d")}; ',
         '結果の link の先で番号':f'let l = {rk("r","d","next")}; match l {{ None => {{ unit }}, Some(h) => {{ let u = {rk("h","zd")}; {IX("u")}unit }}, }}; ','z の中身で番号':'' if dead else f'let u = {rk("zp","zd")}; '+IX('u')}[ob]
        main+='close(Own { r: r, a: a, d: d, n: n }); '
    else: main+={'終えるだけ':'','前の x で読む':f'let u = {rk("xp","zd")}; ','前の y で読む':f'let u = {rk("yp","zd")}; '}.get(ob,'' if dead else f'let u = {rk("zp","zd")}; '+IX('u'))
    main+=('' if dead else zend)+'finalize_domain(zd); u8(1) }, } }, } '
    return H+F+f'export(c) fn go(c: bool, e: bool) -> u8 {{ match try_allocate_one<N>() {{ None => {{ u8(0) }}, Some(gz) => {{ {main}}}, }} }}\nfn main() -> unit {{ unit }}\n'
def bad(c):
    pl,e1,af,fi,zs,ob=c
    for C,E in itertools.product((1,0),(1,0)):
        R={'x':dict(k=1,l=None,d='xd'),'y':dict(k=9,l=None,d='yd'),'z':dict(k=1,l=None,d='zd')}; dead=set(['z'] if zs=='z は終わっている' else []); cnt=[0]
        z=('z',zs!='z は読むだけ'); q={'None・q は y':('y',1),'None・q は x':('x',1)}.get(zs,z)
        if not zs.startswith('None'): R['x']['l']=z
        def use(p,d,w=0):
            if p[0] in dead or R[p[0]]['d']!=d or w and not p[1]: raise Bad
            return R[p[0]]
        def act(k,o):
            p,d,n=o
            if k=='何もしない': return o
            if k in('中身を9に','中身を3に'): use(p,d,1)['k']=9 if '9' in k else 3
            elif k=='番号を9に': return p,d,9
            elif k in('作り直す','Domain も作り直す'):
                use(p,d); dead.add(p[0]); cnt[0]+=1; i=f'n{cnt[0]}'; d=d if k=='作り直す' else 'd'+i; R[i]=dict(k=3,l=None,d=d); return (i,1),d,n
            elif k=='読むだけにする': use(p,d); return (p[0],0),d,n
            elif k=='link を q へ': use(p,d,1)['l']=q
            else:
                l=use(p,d)['l']
                if l:
                    t=use(l,'zd','読む' not in k)
                    if '9' in k: t['k']=9
                    elif 'link を q' in k: t['l']=q
            return o
        def close(o): use(o[0],o[1]); dead.add(o[0][0])
        def fin(t,early=0):
            if fi=='両方終える': close(t); close(y); return None
            if fi=='y を返す' or fi=='選ぶ' and not E and not early: close(t); return y
            close(y); return t
        try:
            x=(('x',1),'xd',1); y=(('y',1),'yd',9); early=0
            hit={'if の腕':C,'else の腕':not C,'2重の腕':C and E,'くり返しの腕':C,'match の腕':C,'替えてから早い return':C,'残りが早い return':C,'呼出しの中の腕':C}.get(pl,1)
            if hit:
                for _ in range(2 if pl.startswith('くり返し') else 1): x=act(e1,x)
            if pl=='替えてから早い return' and C or pl=='残りが早い return' and not C: w=fin(x,1)
            else: w=fin(act(af,x))
            ix=lambda v:(_ for _ in()).throw(Bad) if v>3 else None
            if w:
                p,d,n=w
                if ob=='結果の中身で番号': ix(use(p,d)['k'])
                elif ob=='結果の番号で番号': ix(n)
                elif ob=='結果に書く': use(p,d,1)
                elif ob=='前の x で読む': use(('x',1),d)
                elif ob=='前の y で読む': use(('y',1),d)
                elif ob=='結果の link の先で番号':
                    l=use(p,d)['l']
                    if l: ix(use(l,'zd')['k'])
                elif ob=='z の中身で番号' and 'z' not in dead: ix(R['z']['k'])
                close(w)
            else:
                if ob.startswith('前の'): raise Bad
                if ob=='z の中身で番号' and 'z' not in dead: ix(R['z']['k'])
        except Bad: return True
    return False
L=[c for c in itertools.product(PL,EV,AF,FI,ZS,OB)
   if (c[4] in('z','None') or any('link' in k for k in c[1:3])) and (c[3]!='両方終える' or c[5] in('終えるだけ','前の x で読む','前の y で読む','z の中身で番号'))
   and not(c[4]=='None' and not any('link' in k for k in c[1:3]) and 'link' in c[5])]
if __name__=='__main__':
    A=sys.argv[1:]
    if A[0]=='show': c=L[int(A[1])]; print('//','悪' if bad(c) else '良',*c); print(text(c)); sys.exit()
    if A[0]=='固定':
        import hashlib; h=hashlib.sha256(); b=0
        for c in L: t=bad(c); b+=t; h.update((text(c)+str(int(t))).encode())
        print(len(L),'本、悪',b,'sha256',h.hexdigest()); sys.exit()
    n=int(A.pop(0)[2:]) if A[0][:2]=='-n' else 1; X=[(i,L[i],bad(L[i]),text(L[i])) for i in range(0,len(L),n)]; print(len(L),'本の中の',len(X),'本、悪',sum(x[2] for x in X)); base=None
    def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
    for K in A:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x[3]),X))
        print(K,dict(collections.Counter(('悪' if x[2] else '良',m or '受理') for x,(r,m) in zip(X,R)).most_common(16)))
        h=[x for x,(r,m) in zip(X,R) if r==0 and x[2]]; print('  !!! 誤受理',len(h),[x[0] for x in h][:12])
        for j in range(6):
            if h: print('    ',dict(collections.Counter(x[1][j] for x in h).most_common(8)))
        if base: print('  失う良',sum(u[0]==0 and w[0]!=0 and not x[2] for x,u,w in zip(X,base,R)),'新しい良',sum(u[0]!=0 and w[0]==0 and not x[2] for x,u,w in zip(X,base,R)))
        if base and os.environ.get('BARE') and K==A[-1]: z=[x[0] for x,u,w in zip(X,base,R) if u[0]!=0 and w[0]==0]; print('  *** 本体なしだけ受理',len(z),z[:12])
        base=base or R; ex={}; [ex.setdefault(m,x[0]) for x,(r,m) in zip(X,R) if r and not x[2]]; print('  断る良の例',ex)
