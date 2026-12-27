# 再帰の仮引数どうしの重なり方を、型の組ごとに全部試す。1つの物 r から、場所を2つ（か3つ）選んで渡す。
#   python3 overlap.py newlangc [3] [h]     3：引数を1つ足し、再帰の中で初めて重なる形。h：書いて割る所を、輪に入らない関数に移す
# 本体は「aの中の葉に3を書く。bの中の葉に0を書く。aの葉を読んで割る」。2つの葉が同じ場所なら必ず0で割るので、断らないと誤り
# 葉が重ならない組は、受理しても断ってもよい（断った数は記録）。bの書込みを抜いた形は受理するはず（見つける力の確かめ）
import sys,subprocess,tempfile,itertools,collections
from concurrent.futures import ThreadPoolExecutor
T={'W':[('a','usize'),('b','usize')],'X':[('w','W'),('u','W'),('k','usize')],'Y':[('x','X'),('w','W'),('n','usize')]}
ROOT=['Y','Array<usize,3>','Array<W,3>','Array<X,2>','Array<Array<usize,2>,2>']
DECL='struct W { a: usize, b: usize }\nstruct X { w: W, u: W, k: usize }\nstruct Y { x: X, w: W, n: usize }\n'
def split(t):
    if not t.startswith('Array<'): return None
    i=t.rindex(','); return t[6:i],int(t[i+1:-1])
def value(t):       # 前置きの文と式
    a=split(t)
    if t=='usize': return '','usize(3)'
    if a:
        p,e=value(a[0]); n=f'i{len(t)}'; return p+f'let {n} = {e}; ',f'{t}{{{", ".join([n]*a[1])}}}'
    ps=[value(u) for _,u in T[t]]; return ''.join(p for p,_ in ps),f'{t} {{ '+', '.join(f'{n}: {e}' for (n,_),(_,e) in zip(T[t],ps))+' }'
def inner(t):       # t の中の場所: (道, 型)。道は、欄の名前か添字
    out=[((),t)]
    for n,u in T.get(t,[]): out+=[((n,)+p,q) for p,q in inner(u)]
    a=split(t)
    if a:
        for i in range(a[1]): out+=[((i,)+p,q) for p,q in inner(a[0])]
    return out
CT=[0]; VIA='h' in sys.argv[2:]
def go_to(base,path,span=False):      # base から道をたどる。1段ごとに名前を付ける
    s='';e=base
    for x in path:
        CT[0]+=1; n=f't{CT[0]}'
        s+=f'let {n} = '+(f'{e}@{x}' if isinstance(x,str) else f'element({e}, usize({x}))' if span else f'element(array_span({e}), usize({x}))')+'; '; e=n; span=False
    return s,e
def args(root):     # 渡せる物: (型, 場所の道, 種類)
    out=[]
    for p,t in inner(root):
        out.append((f'ref<write,{t}>',p,'ref'))
        a=split(t)
        if a: out+=[(f'span<write,{a[0]}>',p,'span'),(f'span<write,{a[0]}>',p,'sub')]
    return out
def reach(ty,p,kind):   # 引数の中の葉: (絶対の道, 引数からの道)
    t=ty[ty.index(',')+1:-1]
    if kind=='ref': return [(p+q,q) for q,u in inner(t) if u=='usize']
    return [(p+(1+i if kind=='sub' else i,)+q,(i,)+q) for i in (0,1) for q,u in inner(t) if u=='usize']
def actual(A,z):
    s,e=go_to(z,A[1]); return s,e if A[2]=='ref' else f'array_span({e})' if A[2]=='span' else f'subspan(array_span({e}), usize(1), len(array_span({e})) - usize(1))'
def text(root,A,B,la,lb,mode,third=False):
    CT[0]=0; ta,tb=A[0],B[0]
    cond=' && '.join(f'usize({l[1][0]}) < len({x})' for l,x,X in((la,'a',A),(lb,'b',B)) if X[2]!='ref')
    s1,e1=go_to('a',la[1],A[2]!='ref'); s2,e2=go_to('b',lb[1],B[2]!='ref')
    if cond=='' : pass
    body=s1+s2+f'store({e1}, usize(3)); '+(f'store({e2}, usize(0)); ' if mode=='bad' else '')+f'let v = read({e1}); let d = usize(9) / v; if (n == usize(0)) {{ d }} else {{ f(a, '+('c, c' if third else 'b')+', n - usize(1)) }'
    if cond: body=f'if ({cond}) {{ {body} }} else {{ usize(0) }}'
    if VIA: # 書いて割る所を、輪に入らない関数 h に移す
        h=body[:body.index('if (n == usize(0)) {')]+'d'+(' } else { usize(0) }' if cond else '')
        hd=f'fn h(a: {ta}, b: {tb}) -> usize {{ {h} }}\n'; body='let d = h(a, b); if (n == usize(0)) { d } else { f(a, '+('c, c' if third else 'b')+', n - usize(1)) }'
    else: hd=''
    p,e=value(root); a1,x1=actual(A,'z'); a2,x2=actual(B,'z'); a3,x3=actual(B,'y')
    call=f'{a1}{a2}'+(f'{a3}f({x1}, {x3}, {x2}, usize(2))' if third else f'f({x1}, {x2}, usize(1))')
    if third: call=f'loan_write(q) {{ |y| {call} }}'
    return DECL+hd+f'fn f(a: {ta}, b: {tb}'+(f', c: {tb}' if third else '')+f', n: usize) -> usize {{ {body} }}\nfn main() -> unit {{ {p}let r = {e}; '+('let q = r; ' if third else '')+f'let k = loan_write(r) {{ |z| {call} }}; unit }}\n'
def main():
    k=sys.argv[1]; third='3' in sys.argv[2:]; jobs={}
    for root in ROOT:
     P=args(root)
     for A,B in itertools.product(P,P):
        for la in reach(*A):
            for lb in reach(*B):
                if la[0]!=lb[0]: continue
                key=(root,A,B,la,lb)
                jobs[key]=key
    def one(j):
        root,A,B,la,lb=j
        with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
            def go(m):
                h.seek(0); h.truncate(); h.write(text(root,A,B,la,lb,m,third)); h.flush()
                q=subprocess.run([k,'--check',h.name],capture_output=True,text=True); e=q.stderr; return e[e.find('[')+1:e.find(']')] if q.returncode else '受理',e.split('\n')[0]
            return j,go('bad'),go('good')
    c=collections.Counter(); g=collections.Counter()
    with ThreadPoolExecutor(4) as p:
        for (root,A,B,la,lb),b,o in p.map(one,jobs.values()):
            c[b[0]]+=1; g[o[0]]+=1
            power=o[0]=='受理'; c['見つける力がある（悪い書込みを抜くと受理）']+=power
            if b[0]=='受理': print('!!! 誤受理',root,A,B,la[1],lb[1])
            elif b[0] not in('USIZE-DIVISION-NONZERO','USIZE-DIVISION-ZERO','RECURSIVE-OVERLAP') and c[b[0]]<3: print('   別の理由',A[0],B[0],b[1][-150:])
    print(len(jobs),'組',dict(c)); print('書込みを抜いた形',dict(g))
main()
