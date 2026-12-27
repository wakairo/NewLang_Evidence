"""答えの使い回し：同じ物を2つ渡す呼出し。安全かどうかが、呼ぶ側だけが知る事実で決まる。1回目は守り、2回目は守らない（順も逆に）。asked_caller の印を外した版を見つける例。
python3 aliasfact.py 版…   危ない呼出しがあるのに受理したら !!!"""
import subprocess,sys,itertools,collections
from pairs import run
from concurrent.futures import ThreadPoolExecutor
P='p: ref<write,usize>, q: ref<write,usize>, v: usize, w: usize'
B={ # 定義は、p と q が別の物なら安全。同じ物なら、右の条件で安全
'割る':('let x = read(p); if (usize(0) < x) { store(q, v); let y = read(p); usize(9) / y } else { usize(1) }','usize(0) < v'),
'引く':('let x = read(p); if (x < usize(9)) { store(q, v); let y = read(p); usize(9) - y } else { usize(1) }','v < usize(9)'),
'2つの値':('let x = read(p); if (x <= w) { store(q, v); let y = read(p); w - y } else { usize(1) }','v <= w'),
'足す':('let x = read(p); if (x < usize(9)) { store(q, v); let y = read(p); y + usize(1) } else { usize(1) }','v < usize(50)'),
'来ない腕':('store(p, usize(1)); store(q, v); let y = read(p); if (y == usize(0)) { usize(1) / usize(0) } else { usize(2) }','usize(0) < v'),
'くり返し':('let x = read(p); if (usize(0) < x) { store(q, v); let y = read(p); loop (i = usize(0)) { if (i < usize(3)) { let z = usize(9) / y; continue(i + usize(1)); } else { break i; } } } else { usize(1) }','usize(0) < v')}
T={ # 呼ぶ側の比べた結果を bool で渡す。定義は p と q が別なら安全。同じ物なら、t がその比べの時だけ安全
'boolで引く':('let x = read(p); if (x <= w) { store(q, v); let y = read(p); if (t) { w - y } else { usize(0) } } else { usize(1) }','v <= w'),
'boolで割る':('let x = read(p); if (usize(0) < x) { store(q, v); let y = read(p); if (t) { usize(9) / y } else { usize(0) } } else { usize(1) }','usize(0) < v'),
'boolの逆の腕':('let x = read(p); if (x <= w) { store(q, v); let y = read(p); if (t) { usize(0) } else { w - y } } else { usize(1) }','w < v'),
'boolで来ない腕':('store(p, usize(1)); store(q, v); let y = read(p); if (t) { if (y == usize(0)) { usize(1) / usize(0) } else { usize(3) } } else { usize(2) }','usize(0) < v')}
def btext(b,deep,o,e):
    Q=P+', t: bool'; body,g=T[b]; h=f'fn h({Q}) -> usize {{ {body} }}\n'; c='h'
    for i in range(deep): h+=f'fn h{i}({Q}) -> usize {{ let r = {c}(p, q, v, w, t); r }}\n'; c=f'h{i}'
    good=f'let t@ = {g}; let a@ = {c}(o, o, v, w, t@); '; bad={'違う比べ':'let t@ = u < w; ','逆':'let t@ = '+{'v <= w':'w < v','usize(0) < v':'v == usize(0)','w < v':'v <= w'}[g]+'; ','引数':'let t@ = z; ','別の値の比べ':'let t@ = '+g.replace('v','u')+'; '}
    k,o2=o; s=[good if x=='良' else bad[k]+f'let a@ = {c}(o, o, v, w, t@); ' for x in o2]
    m=''.join(x.replace('@',str(i)) for i,x in enumerate(s))
    f=f'fn f(o: ref<write,usize>, v: usize, w: usize, u: usize, z: bool) -> usize {{ {m}usize(0) }}\n'
    m2='export(c) fn go(nonnull o: ref<write,usize>, v: usize, w: usize, u: usize) -> usize { let z = u == usize(3); let r = f(o, v, w, u, z); r }\n' if e else ''
    return h+f+m2+'fn main() -> unit { unit }\n','悪' not in o2
def text(b,deep,o,e,own):
    if b in T: return btext(b,deep,o,e)
    body,g=B[b]; h=f'fn h({P}) -> usize {{ {body} }}\n'; c='h'
    for i in range(deep): h+=f'fn h{i}({P}) -> usize {{ let r = {c}(p, q, v, w); r }}\n'; c=f'h{i}'
    # p のもとは仮引数の ref か、手元の変数
    call=f'{c}(o, o, v, w)' if own=='ref' else f'loan_write(t) {{ |o| {c}(o, o, v, w) }}'
    A=f'if ({g}) {{ let a = {call}; unit }} else {{ unit }}; '; Z=f'let z = {call}; '; N=f'if ({g}) {{ unit }} else {{ return usize(0); }}; '
    m={'守って、素で':A+Z,'素で、守って':Z+A,'守るだけ':A,'守って2回':A+A.replace('let a','let b'),'裏の腕':f'if ({g}) {{ let a = {call}; unit }} else {{ let a = {call}; unit }}; ','前で守る':N+Z+Z.replace('let z','let y')}[o]
    f=(f'fn f(o: ref<write,usize>, v: usize, w: usize) -> usize {{ {m}usize(0) }}\n' if own=='ref' else f'fn f(v: usize, w: usize) -> usize {{ let t = usize(5); {m}usize(0) }}\n')
    m2='export(c) fn go('+('nonnull o: ref<write,usize>, ' if own=='ref' else '')+'v: usize, w: usize) -> usize { let r = f('+('o, ' if own=='ref' else '')+'v, w); r }\n' if e else ''
    return h+f+m2+'fn main() -> unit { unit }\n', o in('守るだけ','守って2回','前で守る')
if __name__=='__main__':
    X=sys.argv[1:]; J=list(itertools.product(B,(0,1,2),('守って、素で','素で、守って','守るだけ','守って2回','裏の腕','前で守る'),(0,1),('ref','手元')))+[(b,d,(k,s),e,'') for b in T for d in(0,1,2) for k in('違う比べ','逆','引数','別の値の比べ') for s in('良','良良','良悪','悪良','悪','良悪良') for e in(0,1)]; C={x:collections.Counter() for x in X}
    def one(j): t,ok=text(*j); return j,ok,[run(x,t) for x in X]
    with ThreadPoolExecutor(4) as ex:
        for j,ok,r in ex.map(one,J):
            for x,y in zip(X,r):
                C[x]['良' if ok else '悪','受理' if y[0]==0 else '断る '+y[1]]+=1
                if y[0]==0 and not ok: C[x]['!!!']+=1; C[x]['!!!']<4 and print('!!!',x,j)
    for x in X: print(x,dict(C[x]))
