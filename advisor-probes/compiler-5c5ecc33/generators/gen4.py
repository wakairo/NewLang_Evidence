O='/tmp/p/v'
A='Array<u8,8>{'+', '.join(f'u8({i+1})' for i in range(8))+'}'
def w(n,pre,b): open(f'{O}/{n}.nl','w').write(pre.replace('OP','<=' if n.endswith('BAD') else '<')+f'fn f(a: ref<read,Array<u8,8>>, off: usize, i: usize, c: bool) -> u8 {{\n let s = array_span(a);\n {b}\n}}\nfn main() -> unit {{ let a = {A}; let x = loan_read(a) {{ |r| f(r, usize(2), usize(3), true) }}; assert(x == u8(6)); unit }}\n')
Z='{ u8(0) }'
B='struct B { v: usize, z: u8 }\n'
R='if (i OP X) { read(element(s, off + i)) } else '+Z
def both(n,pre,b):
    for k,op in (('ok','<'),('BAD','<=')): w(f'{n}_{k}',pre,b.replace('OP',op))
G=lambda x:'if (off <= usize(8)) { '+x+' } else '+Z
# minimal forms and the obvious rewrites
both('fnplain','fn mk(off: usize) -> usize { assert(off <= usize(8)); usize(8) - off }\n',G('let v = mk(off); '+R.replace('X','v')))
both('product_only',B,G('let e = usize(8) - off; let b = B { v: e, z: u8(1) }; let B { v, z } = b; '+R.replace('X','v')))
both('product_keep',B,G('let e = usize(8) - off; let b = B { v: e, z: u8(1) }; let B { v, z } = b; '+R.replace('X','e')))
both('product_off',B,G('let b = B { v: off, z: u8(1) }; let B { v, z } = b; let room = usize(8) - v; if (i OP room) { read(element(s, v + i)) } else '+Z))
both('cond_expr','','let room = if (off <= usize(8)) { usize(8) - off } else { usize(0) }; '+R.replace('X','room'))
both('min','',G('let room = usize(8) - off; let n = if (i < room) { i } else { room }; let q = subspan(s, off, n); if (usize(0) OP len(q)) { let z = read(element(q, usize(0))); u8(6) } else '+Z))
both('min_fn','fn min(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }\n',G('let room = usize(8) - off; let n = min(i, room); let q = subspan(s, off, n); if (usize(0) OP len(q)) { let z = read(element(q, usize(0))); u8(6) } else '+Z))
both('min_loop','fn min(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }\n',G('let room = usize(8) - off; let n = min(i, room); loop (j = usize(0), t = u8(6)) { if (j OP n) { let z = read(element(s, off + j)); continue(j + usize(1), t); } else { break t; } }'))
both('recheck',B,G('let b = B { v: usize(8) - off, z: u8(1) }; let B { v, z } = b; if (i OP v) { let k = off + i; if (k < usize(8)) { read(element(s, k)) } else '+Z+' } else '+Z))
both('state',"struct St { off: usize, n: usize }\n",'let q = St { off: off, n: i }; let St { off: o, n: m } = q; u8(6)')
both('stateref',"struct St { off: usize, n: usize }\nfn g(a: ref<read,Array<u8,8>>, q: ref<read,St>, i: usize) -> u8 { let s = array_span(a); let o = read(q@off); if (o <= usize(8)) { let room = usize(8) - o; if (i OP room) { read(element(s, o + i)) } else { u8(0) } } else { u8(0) } }\n",'let q = St { off: off, n: i }; loan_read(q) { |p| g(a, p, i) }')
both('subsub','','if (off <= i) { let q = subspan(s, off, i - off); u8(6).x } else '+Z) if False else None
w('subsub_BAD','','if (off <= usize(8)) { let q = subspan(s, off, usize(8) - off); if (usize(0) < len(q)) { let z = subspan(q, usize(1), len(q) - usize(1)); read(element(z, usize(0))) } else { u8(0) } } else { u8(0) }')
