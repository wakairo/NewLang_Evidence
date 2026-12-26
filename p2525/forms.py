"""python3 forms.py COMPILER...: right forms that are refused (#2525), each beside one wrong change."""
import subprocess,sys
G='let size = len(s); if (n > size) { return usize(0); } else { unit }; '
F={
# a: a Break in one arm, the rest of the body knows the other
'a-break-else-unit':('loop (m = len(s)) { if (m == usize(0)) { break m; } else { unit }; let e = read(element(s, m - usize(1))); if (e == u8(32)) { continue(m - usize(1)); } else { break m; } }',('m == usize(0)','m == usize(1)')),
'a-continue-else-unit':('loop (i = usize(0)) { if (i >= len(s)) { break i; } else { unit }; let e = read(element(s, i)); continue(i + usize(1)); }',('i >= len(s)','i > len(s)')),
'a-continue-arm':('loop (i = usize(0), m = n) { if (m == usize(0)) { if (i < usize(3)) { continue(i + usize(1), len(s)); } else { break m; } } else { unit }; let q = m - usize(1); continue(i, q); }',('m == usize(0)','m == usize(1)')),
'a-return':('loop (m = len(s)) { if (m == usize(0)) { return m; } else { unit }; let e = read(element(s, m - usize(1))); if (e == u8(32)) { continue(m - usize(1)); } else { break m; } }',('m == usize(0)','m == usize(1)')),
# b: a remainder carried to the next iteration
'b-rem':('let r = loop (i = usize(0), a = u32(1)) { if (i < len(s)) { let x = u32(read(element(s, i))); let w = a + x; let t = w % u32(65521); continue(i + usize(1), t); } else { break a; } }; usize(0)',('% u32(65521)','% u32(4294967295)')),
'b-rem-two':('let r = loop (i = usize(0), a = u32(1), b = u32(0)) { if (i < len(s)) { let x = u32(read(element(s, i))); let w = a + x; let t = w % u32(65521); let v = b + t; continue(i + usize(1), t, v % u32(65521)); } else { break a; } }; usize(0)',('v % u32(65521)','v')),
'b-index':('if (len(s) == usize(0)) { return usize(0); } else { unit }; loop (i = usize(0), h = usize(0)) { if (i < n) { let e = read(element(s, h)); let k = h + usize(1); let h2 = if (k < len(s)) { k } else { usize(0) }; continue(i + usize(1), h2); } else { break h; } }',('k < len(s)','k <= len(s)')),
'b-index-rem':('let size = len(s); if (size == usize(0)) { return usize(0); } else { unit }; loop (i = usize(0), h = usize(0)) { if (i < n) { let e = read(element(s, h)); let k = h + usize(1); continue(i + usize(1), k % size); } else { break h; } }',('k % size','k')),
# c: a count that is used as an extent only after the loop
'c-count':('let k = loop (i = usize(0), c = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == u8(0)) { continue(i + usize(1), c); } else { continue(i + usize(1), c + usize(1)); } } else { break c; } }; len(subspan(s, usize(0), k))',('c + usize(1)','c + usize(2)')),
'c-count-n':(G+'let k = loop (i = usize(0), c = usize(0)) { if (i < n) { if (read(element(s, i)) == u8(0)) { continue(i + usize(1), c); } else { continue(i + usize(1), c + usize(1)); } } else { break c; } }; len(subspan(s, usize(0), k))',('c + usize(1)','c + usize(2)')),
'c-count-down':('let k = loop (i = len(s), c = usize(0)) { if (i > usize(0)) { let j = i - usize(1); if (read(element(s, j)) == u8(0)) { continue(j, c); } else { continue(j, c + usize(1)); } } else { break c; } }; len(subspan(s, usize(0), k))',('c + usize(1)','c + usize(2)')),
'c-count-used':('let k = loop (i = usize(0), c = usize(0)) { if (i < len(s)) { let g = read(element(s, c)); if (read(element(s, i)) == u8(0)) { continue(i + usize(1), c); } else { continue(i + usize(1), c + usize(1)); } } else { break c; } }; len(subspan(s, usize(0), k))',('c + usize(1)','c + usize(2)')),
# d: two states that swap
'd-swap':(G+'let k = loop (i = usize(0), m = n, o = usize(0)) { if (i < usize(3)) { continue(i + usize(1), o, m); } else { break m; } }; size - k',('o = usize(0)','o = usize(9)')),
'd-swap-used':(G+'loop (i = usize(0), m = n, o = usize(0)) { if (i < usize(3)) { let q = size - m; continue(i + usize(1), o, m); } else { break m; } }',('o = usize(0)','o = usize(9)')),
'd-swap-start':(G+'loop (i = usize(0), m = n, o = n) { if (i < usize(3)) { let q = size - m; continue(i + usize(1), o, m); } else { break m; } }',('o, m)','o, m + usize(1))')),
'd-rotate':(G+'loop (i = usize(0), m = n, o = usize(0), p = size) { if (i < usize(3)) { let q = size - m; continue(i + usize(1), o, p, m); } else { break m; } }',('p = size','p = usize(9)')),
# e: the result of one loop in the next one, or in the loop around it
'e-next':(G+'let k = loop (i = usize(0), m = n) { if (i < usize(3)) { continue(i + usize(1), m); } else { break m; } }; loop (j = usize(0), h = k) { if (j < usize(3)) { let q = size - h; continue(j + usize(1), h); } else { break h; } }',('n > size','n > size + usize(0) && n > usize(9)')),
'e-next-index':('let end = loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == u8(0)) { break i; } else { continue(i + usize(1)); } } else { break i; } }; loop (j = usize(0)) { if (j < end) { let e = read(element(s, j)); continue(j + usize(1)); } else { break j; } }',('j < end','j <= end')),
'e-next-down':('let end = loop (i = len(s)) { if (i > usize(0)) { if (read(element(s, i - usize(1))) == u8(0)) { continue(i - usize(1)); } else { break i; } } else { break i; } }; loop (j = usize(0)) { if (j < end) { let e = read(element(s, j)); continue(j + usize(1)); } else { break j; } }',('j < end','j <= end')),
'e-inner':('loop (i = usize(0)) { if (i < len(s)) { let e = loop (j = i) { if (j < len(s)) { if (read(element(s, j)) == u8(32)) { break j; } else { continue(j + usize(1)); } } else { break j; } }; let w = subspan(s, i, e - i); if (e < len(s)) { continue(e + usize(1)); } else { break e; } } else { break i; } }',('e + usize(1)','e + usize(2)')),
'e-inner-skip':('loop (i = usize(0)) { if (i < len(s)) { let e = loop (j = i) { if (j < len(s)) { if (read(element(s, j)) == u8(32)) { break j; } else { continue(j + usize(1)); } } else { break j; } }; if (e < len(s)) { let x = read(element(s, e)); continue(e + usize(1)); } else { break e; } } else { break i; } }',('e < len(s)','e <= len(s)')),
# g: each arm gives the value its own bound
'g-arm':('let size = len(s); if (n >= size) { return usize(0); } else { unit }; let j = usize(read(element(s, usize(0)))); if (j <= n) { let k = if (j < n) { j + usize(1) } else { j }; let e = read(element(s, k)); k } else { usize(0) }',('j < n','j <= n')),
'g-arm-out':('let size = len(s); let k = if (n < size) { n } else { return usize(0); }; let e = read(element(s, k)); k',('n < size','n <= size')),
'g-arm-one':('let size = len(s); if (size == usize(0)) { return usize(0); } else { unit }; let k = if (n < size) { n } else { size - usize(1) }; let e = read(element(s, k)); k',('size - usize(1)','size')),
'g-arm-fact-inside':('let size = len(s); let k = if (n < size) { let e = read(element(s, n)); n } else { usize(0) }; if (k < size) { let e = read(element(s, k)); k } else { k }',('if (k < size)','if (k <= size)')),
'g-arm-other-value':('let size = len(s); let k = if (n < size) { usize(0) } else { usize(0) }; if (n < size) { let e = read(element(s, n)); k } else { k }',('if (n < size) { let','if (k <= n) { let')),
'g-match':('let size = len(s); if (n >= size) { return usize(0); } else { unit }; let o = if (n > usize(3)) { Option<usize>::Some(n) } else { Option<usize>::None }; let k = match o { None => { n }, Some(v) => { v - usize(1) }, }; let e = read(element(s, k)); k',('v - usize(1)','v + usize(1)')),
'g-nested':('let size = len(s); if (n >= size) { return usize(0); } else { unit }; let k = if (n > usize(3)) { if (n > usize(5)) { n - usize(5) } else { n - usize(1) } } else { n }; let e = read(element(s, k)); k',('n - usize(1)','n + usize(1)')),
'g-in-loop':('loop (i = usize(0), h = usize(0)) { if (i < n) { if (h < len(s)) { let e = read(element(s, h)); let h2 = if (e == u8(0)) { h + usize(1) } else { h }; let w = subspan(s, usize(0), h2); continue(i + usize(1), h2); } else { break h; } } else { break h; } }',('h + usize(1)','h + usize(2)')),
'h-double':('let size = len(s); if (n >= size) { return usize(0); } else { unit }; if (size > usize(1000)) { return usize(0); } else { unit }; loop (k = n, j = n * usize(2)) { let e = read(element(s, k)); if (j < size) { continue(j, j * usize(2)); } else { break k; } }',('j < size','j <= size')),
# known gaps of definition and call
'g-two-down':(G+'loop (p = usize(0), a = n, b = n) { if (a > usize(0)) { continue(p + usize(1), a - usize(1), b - usize(1)); } else { break p; } }',('b = n','b = usize(0)')),
'g-from':(G+'loop (i = usize(0), from = n) { if (from < size) { let e = read(element(s, from)); continue(i + usize(1), from + usize(1)); } else { break i; } }',('from < size','from <= size')),
}
CALL='fn main() -> unit { let a = Array<u8,%d>{%s}; let r = loan_read(a) { |x| f(array_span(x), usize(%d)) }; unit }\n'
def text(b,m='fn main() -> unit { unit }\n'): return 'fn f(s: span<read,u8>, n: usize) -> usize { '+b+' }\n'+m
def run(k,t,*o):
    q=subprocess.run([k,*o,'/dev/stdin'],input=t,capture_output=True,text=True); e=q.stderr; return 'OK' if q.returncode==0 else e[e.find('[')+1:e.find(']')]+'@'+e.split(':')[2].split('-')[0]
if __name__=='__main__':
    for k in sys.argv[1:]:
        print('==',k)
        for n,(b,(x,y)) in F.items():
            assert x in b,(n,x)
            c=[run(k,text(b,CALL%(z,', '.join(['u8(32)']*z),v))) for z,v in((0,0),(1,1),(4,2),(4,3),(4,7))]
            c='called OK' if set(c)=={'OK'} else 'called '+str(c)
            r=run(k,text(b)); print(f'{n:22}',r,'|',c if r=='OK' else '','| wrong:',run(k,text(b.replace(x,y,1))))
