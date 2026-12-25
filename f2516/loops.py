# くり返しをまたぐ長さの証明の、正しい形と1か所だけ壊した形。答えは interp.py が全部の入力で決める。置き場所は PLACE の全部。
# python3 loops.py [newlangc…]   引数なしは答えだけ。誤受理は !!!。C17の出力は、値を渡して呼ぶ main でも調べる。
import sys,subprocess,itertools,collections
from concurrent.futures import ThreadPoolExecutor
from interp import verdict
H='''struct T { d: HeapArray<u8>, u: usize }
struct R { a: usize, b: usize }
fn opt(c: bool, x: usize) -> Option<usize> { if (c) { Option<usize>::Some(x) } else { Option<usize>::None } }
fn see(x: u8) -> unit { unit }
'''
SIG='s: span<read,u8>, t: span<read,u8>, n: usize, c: bool'
E='let e = read(element(%s, %s));'
# name: (statements, value of type usize, [(old, new)])   the value K is what the loop gives; the statements after it use k
C={
'down':(f'loop (i = len(s), a = usize(0)) {{ if (usize(0) < i) {{ let j = i - usize(1); {E%("s","j")} if (c) {{ continue(j, a); }} else {{ continue(j, j); }} }} else {{ break a; }} }}','',
  [('i = len(s)','i = len(t)'),('i = len(s)','i = n'),('let j = i - usize(1)','let j = i'),('continue(j, j)','continue(i + usize(1), j)'),('i = len(s)','i = len(s) + n')]),
'best':('if (usize(0) < len(s)) { loop (i = usize(1), m = usize(0)) { if (i < len(s)) { if (read(element(s, m)) < read(element(s, i))) { continue(i + usize(1), i); } else { continue(i + usize(1), m); } } else { break m; } } } else { return usize(0); }',E%('s','k'),
  [('usize(0) < len(s)','usize(0) <= len(s)'),('m = usize(0)','m = n'),('continue(i + usize(1), i)','continue(i + usize(1), i + usize(1))'),('break m;','break i;'),('usize(0) < len(s)','usize(0) < len(t)'),('i < len(s)','i < len(t)')]),
'left':('let size = len(s); loop (i = usize(0)) { let r = size - i; if (r == usize(0)) { break i; } else { continue(i + usize(1)); } }','let q = subspan(s, usize(0), k);',
  [('i = usize(0)','i = n'),('r == usize(0)','r == usize(7)'),('continue(i + usize(1))','continue(i + usize(2))'),('size = len(s)','size = len(t)')]),
'two':('if (usize(0) < len(s)) { loop (i = usize(0), j = len(s) - usize(1)) { if (i < j) { '+E%('s','i')+' let g = read(element(s, j)); continue(i + usize(1), j - usize(1)); } else { break i; } } } else { return usize(0); }',E%('s','k'),
  [('usize(0) < len(s)','usize(0) <= len(s)'),('j = len(s) - usize(1)','j = len(s)'),('j - usize(1));','j + usize(1));'),('continue(i + usize(1), j - usize(1))','continue(j, i)'),('i < j','i <= j')]),
'rest':('if (n <= len(s)) { loop (p = usize(0), q = n) { if (usize(0) < q) { '+E%('s','p')+' continue(p + usize(1), q - usize(1)); } else { break p; } } } else { return usize(0); }','let w = subspan(s, usize(0), k);',
  [('n <= len(s)','n <= len(t)'),('p = usize(0)','p = usize(1)'),('q - usize(1));','q);'),('continue(p + usize(1)','continue(p + usize(2)'),('break p;','break p + usize(1);')]),
'fill':('if (n <= len(s)) { loop (i = usize(0), w = usize(0)) { if (i < n) { '+E%('s','i')+' if (e == u8(0)) { continue(i + usize(1), w); } else { let g = read(element(s, w)); continue(i + usize(1), w + usize(1)); } } else { break w; } } } else { return usize(0); }','let w = subspan(s, usize(0), k);',
  [('n <= len(s)','n <= len(t)'),('w = usize(0)','w = usize(1)'),('continue(i + usize(1), w);','continue(i, w + usize(1));') ,('w + usize(1));','w + usize(2));'),('i < n','i <= n')]),
'keep':('if (n <= len(s)) { loop (i = usize(0), m = n) { if (i < usize(2)) { continue(i + usize(1), m); } else { break m; } } } else { return usize(0); }','let w = len(s) - k;',
  [('n <= len(s)','n <= len(t)'),('continue(i + usize(1), m)','continue(i + usize(1), i + usize(2))'),('break m;','break i + usize(1);'),('m = n','m = n + usize(1)')]),
'late':('loop (i = usize(0), m = n) { if (i < usize(2)) { continue(i + usize(1), m); } else { break m; } }','if (n < len(s)) { let g = len(s) - k; unit } else { return usize(0); }; '+E%('s','k'),
  [('if (n < len(s))','if (n < len(t))'),('else { return usize(0); }; let','else { unit }; let'),('break m;','if (c) { break m; } else { break i; }'),('m);','i);')]),
'quit':('if (n < len(s)) { loop (i = n) { '+E%('s','i')+' if (c) { if (e == u8(0)) { break i; } else { unit }; unit } else { unit }; if (usize(0) < i) { continue(i - usize(1)); } else { break i; } } } else { return usize(0); }',E%('s','k'),
  [('n < len(s)','n <= len(s)'),('{ break i; } else { unit }; unit','{ break i + usize(1); } else { unit }; unit'),('{ break i; } else { unit }; unit','{ continue(i + usize(1)); } else { unit }; unit'),('n < len(s)','n < len(t)')]),
'heap':('let h = match try_heap_array<u8>(n) { None => { return usize(0); }, Some(z) => { z }, }; let x = loan_read(h) { |r| let v = array_span(r); loop (i = len(v)) { if (usize(0) < i) { let j = i - usize(1); '+E%('v','j')+' continue(j); } else { break i; } } }; release_heap(h); x','',
  [('i = len(v)','i = n + usize(1)'),('i = len(v)','i = len(s)'),('continue(j)','continue(i)') ,('let j = i - usize(1)','let j = i')]),
'used':('let h = match try_heap_array<u8>(n) { None => { return usize(0); }, Some(z) => { z }, }; let o = T { d: h, u: len(s) }; let z = loan_read(o@d) { |r| len(array_span(r)) }; if (o@u <= z) { unit } else { let T { d, u } = o; release_heap(d); return usize(0); }; let m = o@u; let x = loan_read(o@d) { |r| let v = array_span(r); loop (i = m) { if (usize(0) < i) { let j = i - usize(1); '+E%('v','j')+' continue(j); } else { break i; } } }; let T { d, u } = o; release_heap(d); x','',
  [('let m = o@u;','loan_write(o@u) { |w| store(w, len(t)) }; let m = o@u;'),('if (o@u <= z)','if (usize(0) <= z)'),('i = m','i = m + usize(1)'),('let m = o@u;','let m = len(t);')]),
'swap':('if (len(s) <= len(t)) { loop (i = len(s), a = len(t)) { if (usize(0) < i) { let j = i - usize(1); '+E%('s','j')+' let g = read(element(t, j)); continue(j, a); } else { break i; } } } else { return usize(0); }','',
  [('len(s) <= len(t)','len(t) <= len(s)'),('continue(j, a)','continue(a, j)'),('i = len(s), a','i = len(t), a')]),
}
# the condition comes only after the loop: it may be used where it holds, never for the entry of the loop
def after(use,op):
    return ('if (n %s len(s)) { %s unit } else { return usize(0); }; %s'%(op,use,use),[('else { return usize(0); }; ','else { unit }; '),('n %s len(s)'%op,'n %s len(t)'%op),('if (n %s len(s)) {'%op,'if (c) {')])
for nm,u,op in(('sub','let g = len(s) - k;','<='),('elem',E%('s','k'),'<'),('span','let q = subspan(s, usize(0), k);','<=')):
    U,B=after(u,op)
    C['after-down-'+nm]=('loop (i = n) { if (c) { if (usize(0) < i) { continue(i - usize(1)); } else { break i; } } else { break i; } }',U,B+[('i = n','i = n + usize(1)'),('else { break i; } } else','else { break len(t); } } else')])
    C['after-up-'+nm]=('loop (i = usize(0)) { if (c) { if (i < n) { continue(i + usize(1)); } else { break i; } } else { break i; } }',U,B+[('i = usize(0)','i = usize(1)'),('else { break i; } } else','else { break i + usize(1); } } else')])
def use(L,U):
    return f'let k = {{ {L} }}; {U} k'
PLACE={
'plain':lambda L,U:use(L,U),
'arm':lambda L,U:f'let r = if (c) {{ {use(L,U)} }} else {{ usize(0) }}; r',
'arm-result':lambda L,U:f'let k = if (c) {{ {L} }} else {{ return usize(0); }}; {U} k',
'arm-out':lambda L,U:f'let k = if (c) {{ {L} }} else {{ usize(0) }}; {U} k',
'arms-out':lambda L,U:f'let k = if (len(t) == usize(1)) {{ usize(0) }} else {{ if (n == usize(3)) {{ usize(0) }} else {{ {L} }} }}; {U} k',
'match-out':lambda L,U:f'let k = match opt(c, n) {{ None => {{ usize(0) }}, Some(y) => {{ {L} }}, }}; {U} k',
'sum-out':lambda L,U:f'let o = if (c) {{ let k = {{ {L} }}; Option<usize>::Some(k) }} else {{ Option<usize>::None }}; let k = match o {{ None => {{ usize(0) }}, Some(y) => {{ y }}, }}; {U} k',
'field-out':lambda L,U:f'let o = if (c) {{ let k = {{ {L} }}; R {{ a: k, b: n }} }} else {{ R {{ a: usize(0), b: n }} }}; let k = o@a; {U} k',
'match':lambda L,U:f'match opt(c, n) {{ None => {{ usize(0) }}, Some(y) => {{ {use(L,U)} }}, }}',
'after-loop':lambda L,U:f'let b0 = loop (z = usize(0)) {{ if (z < usize(2)) {{ continue(z + usize(1)); }} else {{ break z; }} }}; {use(L,U)}',
'after-return':lambda L,U:f'if (len(t) == usize(1)) {{ return usize(0); }} else {{ unit }}; {use(L,U)}',
'loan':lambda L,U:f'let y0 = R {{ a: usize(1), b: n }}; loan_read(y0@a) {{ |y| {use(L,U)} }}' if 'return' not in L+U else None,
'in-if-later':lambda L,U:f'let k = {{ {L} }}; if (len(t) < usize(9)) {{ {U} unit }} else {{ unit }}; k',
'later-other':lambda L,U:f'let k = {{ {L} }}; if (k < len(s)) {{ {E%("s","k")} unit }} else {{ unit }}; {U} k',
'twice':lambda L,U:f'let k0 = {{ {L} }}; let k = {{ {L} }}; {U} k',
}
def text(b): return (H if 'eap' in b else H.split('\n',1)[1])+f'fn f({SIG}) -> usize {{ {b} }}\nfn main() -> unit {{ unit }}\n'
IN=[(s,t,n,c) for s in ((),(0,),(3,1),(1,4),(5,0,2),(0,1,3)) for t in ((),(1,),(1,2,3,4)) for n in (0,1,2,3,4,5) for c in (True,False)]
def cases():
    for n,(L,U,B) in C.items():
        for pn,p in PLACE.items():
            if p(L,U) is None: continue
            yield f'{n}/{pn}/ok',text(p(L,U))
            for i,(a,b) in enumerate(B):
                assert (L+U).count(a)>=1,(n,a)
                L2,U2=(L.replace(a,b,1),U) if a in L else (L,U.replace(a,b,1)); yield f'{n}/{pn}/bad{i}',text(p(L2,U2))
def called(s):
    a='let a = Array<u8,3>{u8(5), u8(0), u8(2)}; let b = Array<u8,3>{u8(1), u8(2), u8(3)}; '
    return s.replace('fn main() -> unit { unit }','fn main() -> unit { '+a+'let r = loan_read(a) { |x| loan_read(b) { |y| f(array_span(x), array_span(y), usize(2), true) } }; unit }')
def chk(k,s,o=('--check',)):
    q=subprocess.run([k,*o,'/dev/stdin'],input=s,capture_output=True,text=True,timeout=60); t=q.stderr; return 'OK' if q.returncode==0 else 'CRASH' if q.returncode<0 or 'P3-INTERNAL' in t else t[t.find('[')+1:t.find(']')]
if __name__=='__main__':
    X=[(n,s,verdict(s,IN)[0]) for n,s in cases()]; W=[n for n,_,v in X if ('/ok' in n)!=(v is None)]
    print(len(X),'cases; ok',sum(v is None for *_,v in X),'bad',sum(v is not None for *_,v in X),'; answers that differ from the name:',W[:20])
    for k in sys.argv[1:]:
        with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda x:chk(k,x[1]),X))
        c=collections.Counter(('good' if v is None else 'bad',r) for (_,_,v),r in zip(X,R)); print('==',k,c.most_common(12))
        for (n,s,v),r in zip(X,R):
            if v is not None and r=='OK': print('!!!',n,v)
            if r=='CRASH': print('CRASH',n)
        g=[(n,s) for (n,s,v),r in zip(X,R) if r=='OK' and v is None]
        with ThreadPoolExecutor(4) as ex: Z=list(ex.map(lambda x:chk(k,called(x[1]),()),g))
        print('good accepted',len(g),'C17',collections.Counter(Z)); print('  by shape',collections.Counter(n.split('/')[0] for n,_ in g))
