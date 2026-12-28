"""読取り専用の持ち主 a と、その中のどこかを書ける b の、場所の組を全部試す。候補 a616b58d の差を読んだ後に書いた（../f2557/overlap.py の持ち主版）。
python3 ownoverlap.py newlangc [2|c|s]    本体：a の中の葉が0でないと確かめ、b の中の同じ葉へ0を書き、a から読んで割る。必ず断る。書かない形は受理するはず（見つける力）
2：1段目は重ならず、2段目で重なる。c：0を書く代わりに、間に自分を呼ぶ（書かれたかもしれないので必ず断る）
s：同じ型の別の持ち主と、呼ぶたびに入れ替える
深い所（配列の要素の中の配列、直和の中身）は、定義の検査が場所を作れないので、呼出しで断る側に回る。その組も入る"""
import sys,subprocess,tempfile,itertools,collections,re
from concurrent.futures import ThreadPoolExecutor
D='''struct W { a: usize, b: usize }
struct X { w: W, k: usize }
struct H1 { d: HeapArray<usize>, n: usize }
struct H2 { d: HeapArray<W>, w: W }
struct H3 { d: HeapArray<X>, h: H1 }
struct H4 { d: HeapArray<Array<usize,2>>, e: HeapArray<Array<usize,2>> }
struct H5 { d: HeapArray<Array<W,2>>, k: usize }
struct H6 { h: H3, w: X }
'''
T={'W':[('a','usize'),('b','usize')],'X':[('w','W'),('k','usize')],'H1':[('d','HeapArray<usize>'),('n','usize')],'H2':[('d','HeapArray<W>'),('w','W')],'H3':[('d','HeapArray<X>'),('h','H1')],'H4':[('d','HeapArray<Array<usize,2>>'),('e','HeapArray<Array<usize,2>>')],'H5':[('d','HeapArray<Array<W,2>>'),('k','usize')],'H6':[('h','H3'),('w','X')]}
ROOT=['H1','H2','H3','H4','H5','H6']
def arr(t):
    m=re.fullmatch(r'HeapArray<(.*)>',t)
    if m: return m[1],2,True
    m=re.fullmatch(r'Array<(.*),(\d)>',t); return (m[1],int(m[2]),False) if m else None
owner=lambda t: 'HeapArray' in t or any(owner(u) for _,u in T.get(t,[]))
def inner(t):
    out=[((),t)]; a=arr(t)
    for n,u in T.get(t,[]): out+=[((n,)+p,q) for p,q in inner(u)]
    if a: out+=[((i,)+p,q) for i in range(a[1]) for p,q in inner(a[0])]
    return out
C=itertools.count()
def go(e,path,span,k):       # e から道をたどり、着いた所の名前を k に渡す。要素は長さを確かめてから
    if not path: return k(e)
    n=f't{next(C)}'; x=path[0]
    if isinstance(x,str): return f'let {n} = {e}@{x}; '+go(n,path[1:],False,k)
    s=e if span else f'array_span({e})'
    return f'let s{n} = {s}; if (usize({x}) < len(s{n})) {{ let {n} = element(s{n}, usize({x})); {go(n,path[1:],False,k)} }} else {{ unit }};'
def value(t):   # (前置き, 式, 後始末は使わない)
    a=arr(t)
    if t=='usize': return 'usize(3)'
    if a: return f'{t}{{{", ".join([value(a[0])]*a[1])}}}'
    return f'{t} {{ '+', '.join(f'{n}: {value(u)}' for n,u in T[t])+' }'
def text(root,pa,ta,B,la,lb,on,deep):
    pb,tb,kind=B; bt=f'ref<write,{tb}>' if kind=='ref' else f'span<write,{arr(tb)[0]}>'
    across='c' in sys.argv[2:]
    probe=lambda e1: f'if (read({e1}) != usize(0)) {{ '+('if (n != usize(0)) { f(a, b, n - usize(1)) } else { unit }; ' if on and across else '')+(go('b',lb,kind!='ref',lambda e2:f'store({e2}, usize(0));') if on and not across else '')+f' let q = usize(9) / read({e1}); unit }} else {{ unit }};'
    body=go('a',la,False,probe)
    if not body.endswith(';'): body+=';'
    sg=f'a: ref<read,{ta}>, b: {bt}'
    f=f'fn f({sg}, n: usize) -> unit {{ {body} if (n == usize(0)) {{ unit }} else {{ f(a, b, n - usize(1)) }} }}\n' if not deep else f'fn f({sg}, c: {bt}, n: usize) -> unit {{ {body} if (n == usize(0)) {{ unit }} else {{ f(a, c, c, n - usize(1)) }} }}\n'
    swap='s' in sys.argv[2:]
    if swap: f=f'fn f(a: ref<read,{ta}>, o: ref<read,{ta}>, b: {bt}, n: usize) -> unit {{ {body} if (n == usize(0)) {{ unit }} else {{ f(o, a, b, n - usize(1)) }} }}\n'
    # 呼ぶ側は、書ける ref の仮引数 z から両方を渡す
    act=lambda e:e if kind=='ref' else f'array_span({e})'
    call=go('z',pa,False,lambda x:go('z',pb,False,lambda y:f'f({"o, " if swap else ""}{x}, {"y, " if deep else ""}{act(y)}, usize(2));'))
    return D+f+f'fn g(z: ref<write,{root}>'+(f', y: {bt}' if deep else f', o: ref<read,{ta}>' if swap else '')+f') -> unit {{ {call} unit }}\nfn main() -> unit {{ unit }}\n'
def main():
    k=sys.argv[1]; deep='2' in sys.argv[2:]; J=[]
    for root in ROOT:
        P=inner(root)
        for pa,ta in P:
            if not owner(ta) or arr(ta): continue   # ref<_,HeapArray<T>> の仮引数は構文に無い
            for pb,tb in P:
                if owner(tb) and not arr(tb): continue
                ks=([] if owner(tb) else ['ref'])+(['span'] if arr(tb) and not owner(arr(tb)[0]) else [])
                for kind in ks:
                    for la,u in inner(ta):
                        if u!='usize' or (pa+la)[:len(pb)]!=pb: continue
                        J.append((root,pa,ta,(pb,tb,kind),la,(pa+la)[len(pb):]))
    def one(j):
        r=[]
        for on in(1,0):
            with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
                t=text(*j,on,deep); h.write(t); h.flush(); q=subprocess.run([k,'--check',h.name],capture_output=True,text=True); e=q.stderr
                r.append(e[e.find('[')+1:e.find(']')] if q.returncode else '受理')
                if on and not q.returncode: open('/tmp/ownoverlap-bad.nl','w').write(t)
                if not on and q.returncode and '-v' in sys.argv: print(j,e.split('\n')[0][-160:])
        return j,r
    a=collections.Counter(); b=collections.Counter(); bad=0
    with ThreadPoolExecutor(4) as ex:
        for j,(x,y) in ex.map(one,J):
            a[x]+=1; b[y]+=1
            if x=='受理': bad+=1; bad<4 and print('!!! 誤受理',j)
    print(len(J),'組、誤受理',bad,'\n 書く',dict(a),'\n 書かない',dict(b))
main()
