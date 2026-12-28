# 配列の要素の中の配列、直和の中身を、補助関数の引数で渡す形。b が a の中にあると必ず断る
import subprocess,itertools,collections
S='''struct W { a: usize, b: usize }

struct O { d: HeapArray<Array<usize,2>>, w: HeapArray<Array<W,2>>, n: usize }
'''
R={'usize':'let q = usize(9) / read(a@n);'}
V=[('Array<usize,2>','element(array_span(z@d), usize(0))','d','usize','element(array_span(r), usize(0))'),
('Array<usize,2>','element(array_span(z@d), usize(0))','d','S','array_span(r)'),
('Array<W,2>','element(array_span(z@w), usize(0))','w','W','element(array_span(r), usize(1))'),
('Array<W,2>','element(array_span(z@w), usize(0))','w','usize','e1@b'),
('Array<usize,2>','element(array_span(z@d), usize(0))','d','Array<usize,2>','r')]
import sys
for k in sys.argv[1:]:
    c=collections.Counter()
    for (rt,el,h,bt,act),mode,on in itertools.product(V,(0,1),(1,0)):
        b='span<write,usize>' if bt=='S' else f'ref<write,{bt}>'
        zero={'S':'if (usize(0) < len(b)) { store(element(b, usize(0)), usize(0)); } else { unit };','usize':'store(b, usize(0));','W':'store(b@a, usize(0)); store(b@b, usize(0));','Array<usize,2>':'store(element(array_span(b), usize(0)), usize(0));'}[bt]
        T='usize' if h=='d' else 'W'; idx=1 if h=='w' else 0; fl='@b' if h=='w' else ''
        # a から配列の写しを読み、0でないと覚えてから書き、もう一度読む
        body=f'if (usize(0) < len(array_span(a@{h}))) {{ let c = element(array_span(a@{h}), usize(0)); inner(c, b, n) }} else {{ unit }}'
        src=S
        inner=f'fn inner(c: ref<read,{rt}>, b: {b}, n: usize) -> unit {{ let e0 = element(array_span(c), usize({idx})); let e = {'e0@b' if h=='w' else 'e0'}; if (read(e) != usize(0)) {{ {"" if not on else zero if not mode else "if (n != usize(0)) { inner(c, b, n - usize(1)) } else { unit };"} let q = usize(9) / read(e); unit }} else {{ unit }}; if (n == usize(0)) {{ unit }} else {{ inner(c, b, n - usize(1)) }} }}\n'
        src+=inner+f'fn f(a: ref<read,O>, b: {b}, n: usize) -> unit {{ {body}; if (n == usize(0)) {{ unit }} else {{ f(a, b, n - usize(1)) }} }}\n'
        src+=f'fn cell(z: ref<read,O>, r: ref<write,{rt}>) -> unit {{ {'let e1 = element(array_span(r), usize(1)); ' if act=='e1@b' else ''}f(z, {act}, usize(2)) }}\nfn g(z: ref<write,O>) -> unit {{ if (usize(0) < len(array_span(z@{h}))) {{ cell(z, {el}) }} else {{ unit }} }}\nfn main() -> unit {{ unit }}\n'
        open('/tmp/ownpayload.nl','w').write(src); q=subprocess.run([k,'--check','/tmp/ownpayload.nl'],capture_output=True,text=True)
        e=q.stderr; r=e[e.find('[')+1:e.find(']')] if q.returncode else '受理'; c[('書く' if on else '書かない',r)]+=1
        if not on and '-v' in sys.argv and q.returncode: print(bt,mode,e[:260])
    print(k,dict(c))
