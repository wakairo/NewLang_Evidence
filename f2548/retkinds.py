# くり返しの中の return で返せる型の端（#2544）。同じ return を、くり返しの外（if の中）に書いた時と判定を比べる。
# くり返しの中だけ受理なら !!!。facts：返した値について、呼んだ側が信じ過ぎないか（bad が受理なら !!!）。
#   python3 retkinds.py [-v] newlangc…
import sys
from limitsrc import run
N='let h0 = match try_heap_array<u8>(usize(2)) { None => { return %s; }, Some(z) => { z }, }; '
# 名前: (前置き, 仮引数, 結果, return する前の用意, 値, 終わりの値)
T={
'usize':('','','Option<usize>','','Option<usize>::Some(n)','Option<usize>::None'),
'opt-opt':('','','Option<Option<usize>>','','Option<Option<usize>>::Some(Option<usize>::Some(n))','Option<Option<usize>>::None'),
'span-in':('','q: span<read,u8>','Option<span<read,u8>>','','Option<span<read,u8>>::Some(q)','Option<span<read,u8>>::None'),
'span-sub':('','q: span<read,u8>','Option<span<read,u8>>','','Option<span<read,u8>>::Some(subspan(q, usize(0), usize(0)))','Option<span<read,u8>>::None'),
'span-w':('','q: span<write,u8>','Option<span<write,u8>>','','Option<span<write,u8>>::Some(q)','Option<span<write,u8>>::None'),
'ref-in':('','q: ref<read,u8>','Option<ref<read,u8>>','','Option<ref<read,u8>>::Some(q)','Option<ref<read,u8>>::None'),
'ref-sum':('sum S { A(ref<read,u8>), B }\n','q: ref<read,u8>','S','','S::A(q)','S::B'),
'ptr-local':('','','Option<ptr<u8>>','let x = u8(1); let p = loan_read(x) { |r| ptr_from_ref(r) }; ','Option<ptr<u8>>::Some(p)','Option<ptr<u8>>::None'),
'ptr-in':('','q: ptr<u8>','Option<ptr<u8>>','','Option<ptr<u8>>::Some(q)','Option<ptr<u8>>::None'),
'array':('','q: [u8; 4]','Option<[u8; 4]>','','Option<[u8; 4]>::Some(q)','Option<[u8; 4]>::None'),
'domain':('sum S { A(LifetimeDomain), B }\n','','S','let d = begin_lifetime(); ','S::A(d)','S::B'),
'domain-in':('sum S { A(LifetimeDomain), B }\n','q: LifetimeDomain','S','','S::A(q)','S::B'),
'prod':('struct P { a: usize, b: HeapArray<u8> }\nsum S { A(P), B }\n','q: HeapArray<u8>','S','','S::A(P { a: n, b: q })','S::B'),
'heap-w':('','q: ref<write,HeapArray<u8>>','Option<HeapArray<u8>>',N%'Option<HeapArray<u8>>::None','Option<HeapArray<u8>>::Some(replace(q, h0))','Option<HeapArray<u8>>::None'),
'heap-r':('','q: ref<read,HeapArray<u8>>','Option<HeapArray<u8>>','','Option<HeapArray<u8>>::Some(read(q))','Option<HeapArray<u8>>::None'),
'bool':('sum S { A(bool), B }\n','','S','','S::A(c)','S::B'),
'three':('sum S { A(usize), B(u8), C(HeapArray<u8>), D }\n','q: HeapArray<u8>','S','','S::C(q)','S::D'),
'generic':('sum S<T> { A(T), B }\n','','S<u8>','','S<u8>::A(u8(3))','S<u8>::B'),
}
def forms(n):
    p,a,r,pre,v,e=T[n]; e2=('release_heap(q); ' if 'q: HeapArray' in a else '')+e
    H=f'{p}fn f({a}{", " if a else ""}n: usize, c: bool) -> {r} {{ '
    M='\nfn main() -> unit { unit }\n'
    return {'if':H+f'if (c) {{ {pre}return {v}; }} else {{ unit }}; {e2} }}'+M,
     'loop':H+f'loop (i = usize(0)) {{ if (i < n) {{ if (i == usize(1)) {{ {pre}return {v}; }} else {{ unit }}; continue(i + usize(1)); }} else {{ break unit; }} }}; {e2} }}'+M,
     'only':H+f'loop (i = usize(0)) {{ if (i < n) {{ continue(i + usize(1)); }} else {{ {pre}return {v}; }} }} }}'+M}
F='fn find(n: usize, c: bool) -> Option<usize> { loop (i = usize(0)) { if (i < n) { %s continue(i + usize(1)); } else { return Option<usize>::None; } } }\n'
G='fn g(s: span<read,u8>, n: usize, c: bool) -> unit { %s }\nfn main() -> unit { %s }\n'
R='match %s { None => { unit }, Some(k) => { %s }, }'
E='let e = read(element(s, k)); unit'
L='if (usize(0) < len(s)) { %s } else { unit }'
X={ # 名前: 本文、答え
'first/bad':F%'if (c) { return Option<usize>::Some(i); } else { unit };'+G%(L%(R%('find(n, c)',E)),'unit'),
'const/bad':F%'if (c) { return Option<usize>::Some(i); } else { unit };'+G%(L%(R%('find(usize(3), c)',E)),'unit'),
'checked/ok':F%'if (c) { return Option<usize>::Some(i); } else { unit };'+G%(R%('find(n, c)','if (k < len(s)) { '+E+' } else { unit }'),'unit'),
'some0/ok':F%'if (c) { return Option<usize>::Some(usize(0)); } else { unit };'+G%(L%(R%('find(n, c)',E)),'unit'),
'two/bad':F%'if (c) { return Option<usize>::Some(usize(0)); } else { unit }; if (i == usize(1)) { return Option<usize>::Some(usize(9)); } else { unit };'+G%(L%(R%('find(n, c)',E)),'unit'),
'none-arm/bad':F%'if (c) { return Option<usize>::Some(i); } else { unit };'+G%('match find(n, c) { None => { let e = read(element(s, usize(9))); unit }, Some(k) => { unit }, }','unit'),
'sub/bad':F%'if (c) { return Option<usize>::Some(i); } else { unit };'+G%(R%('find(n, c)','let d = usize(5) - k; unit'),'unit'),
'write/bad':'fn find(w: ref<write,usize>, n: usize) -> Option<usize> { loop (i = usize(0)) { if (i < n) { if (i == usize(1)) { store(w, usize(9)); return Option<usize>::Some(i); } else { unit }; continue(i + usize(1)); } else { return Option<usize>::None; } } }\n'+G%(L%'let o = usize(0); let r = loan_write(o) { |w| find(w, n) }; let e = read(element(s, o)); unit','unit'),
'write-each/bad':'fn find(w: ref<write,usize>, n: usize) -> Option<usize> { loop (i = usize(0)) { if (i < n) { store(w, i); if (i == usize(7)) { return Option<usize>::Some(i); } else { unit }; continue(i + usize(1)); } else { return Option<usize>::None; } } }\n'+G%(L%'let o = usize(0); let r = loan_write(o) { |w| find(w, n) }; let e = read(element(s, o)); unit','unit'),
'write-after/ok':'fn find(w: ref<write,usize>, n: usize) -> Option<usize> { loop (i = usize(0)) { if (i < n) { if (i == usize(1)) { store(w, usize(0)); return Option<usize>::Some(i); } else { unit }; continue(i + usize(1)); } else { return Option<usize>::None; } } }\n'+G%(L%'let o = usize(0); let r = loan_write(o) { |w| find(w, n) }; let e = read(element(s, o)); unit','unit'),
'heaplen/bad':'fn mk(n: usize) -> Option<HeapArray<u8>> { loop (i = usize(0)) { if (i < n) { match try_heap_array<u8>(i) { None => { unit }, Some(z) => { return Option<HeapArray<u8>>::Some(z); }, }; continue(i + usize(1)); } else { return Option<HeapArray<u8>>::None; } } }\nfn g(n: usize) -> unit { match mk(n) { None => { unit }, Some(h) => { loan_read(h) { |r| let e = read(element(array_span(r), usize(0))); unit }; release_heap(h) }, } }\nfn main() -> unit { unit }\n',
}
for k in('write/bad','write-each/bad','write-after/ok'):   # 最後を break にした形
    X[k.replace('/','-br/')]=X[k].replace('else { return Option<usize>::None; } } }','else { break unit; } }; Option<usize>::None }')
X['write-num/ok']=X['write-after/ok'].replace('-> Option<usize>','-> usize').replace('return Option<usize>::Some(i)','return i').replace('return Option<usize>::None','return usize(9)')
X['heaplen/ok']=X['heaplen/bad'].replace('let e = read(element(array_span(r), usize(0))); unit','let q = array_span(r); if (usize(0) < len(q)) { let e = read(element(q, usize(0))); unit } else { unit }')
if __name__=='__main__':
    v='-v' in sys.argv; K=[a for a in sys.argv[1:] if a!='-v']
    for k in K:
        print('==',k)
        for n in T:
            r={x:run(k,t) for x,t in forms(n).items()}; o=lambda x:x.startswith('OK')
            print('!!!' if not o(r['if']) and (o(r['loop']) or o(r['only'])) or any('OK/' in x for x in r.values()) else ' x ' if o(r['if']) and not(o(r['loop']) and o(r['only'])) else '   ',n,r)
        for n,t in X.items(): r=run(k,t); print('!!!' if r[:2]=='OK' and '/bad' in n else ' x ' if r!='OK' and '/ok' in n else '   ',n,r)
