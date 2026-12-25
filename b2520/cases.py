"""Writes the Pank programs of #2520 item 3 into the current directory."""
def w(n,s): open(n+'.nl','w').write(s.strip()+'\n')
A8="Array<u8,8>{u8(97), u8(37), u8(98), u8(0), u8(0), u8(0), u8(0), u8(0)}"
# marks over a span of run-time length
M='''fn core(s: span<read,u8>) -> usize {
    let n = len(s);
    loop (i = usize(0), found = usize(0)) {
        if (i < n) {
            if (read(element(s, i)) == u8(37)) {
                BODY
            } else { continue(i + usize(1), found); }
        } else { return found; }
    }
}
fn main() -> unit { let t = %s; let n = loan_read(t) { |r| core(array_span(r)) }; assert(n == usize(1)); unit }'''%A8
G="let next = i + usize(1); if (next >= n) { return found; } else { unit };\n                "
X="if (read(element(s, next)) == u8(98)) { CNT } else { continue(next + usize(1), found); }"
w('marks_plain',M.replace('BODY',G+X.replace('CNT',"if (found < n) { continue(next + usize(1), found + usize(1)); } else { return found; }")))
w('marks_unch',M.replace('BODY',G+X.replace('CNT',"assert(found < n); continue(next + usize(1), found + usize(1));")))
w('marks_trust',M.replace('BODY',"let next = i + usize(1); assert(next < n); "+X.replace('CNT',"assert(found < n); continue(next + usize(1), found + usize(1));")))
S='''fn core(dst: span<write,u8>, src: span<read,u8>, n: usize, off: usize) -> bool {
    PRE
    let left = n - off;
    PRE2
    loop (i = usize(0)PARAM) {
        if (i < left) {
            BODY
        } else { return true; }
    }
}
fn main() -> unit { let d = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)}; let s = %s;
 let r = loan_write(d) { |w| loan_read(s) { |q| core(array_span(w), array_span(q), usize(8), usize(3)) } }; assert(r); unit }'''%A8
P1="if (n > len(src)) { return false; } else { unit }; if (off > n) { return false; } else { unit };"; P2="if (left > len(dst)) { return false; } else { unit };"
w('strip_plain',S.replace('PRE2',P2).replace('PRE',P1).replace('PARAM',', from = off').replace('BODY',"if (from >= n) { return false; } else { unit }; store(element(dst, i), read(element(src, from))); continue(i + usize(1), from + usize(1));"))
w('strip_direct',S.replace('PRE2',P2).replace('PRE',P1).replace('PARAM','').replace('BODY',"store(element(dst, i), read(element(src, off + i))); continue(i + usize(1));"))
w('strip_unch',S.replace('PRE2',P2).replace('PRE',P1).replace('PARAM',', from = off').replace('BODY',"assert(from < n); store(element(dst, i), read(element(src, from))); continue(i + usize(1), from + usize(1));"))
w('strip_trust',S.replace('PRE2',"let m = len(dst); let k = len(src);").replace('PRE',"assert(off <= n);").replace('PARAM',', from = off').replace('BODY',"assert(i < m); assert(from < k); store(element(dst, i), read(element(src, from))); continue(i + usize(1), from + usize(1));"))
C='''fn core(dst: span<write,TT>, src: span<read,TT>) -> unit {
    let n = len(src); let m = len(dst); PRE
    loop (i = usize(0)) { if (i < n) { BODY store(element(dst, i), read(element(src, i))); continue(i + usize(1)); } else { return unit; } }
}
fn main() -> unit { let d = Array<TT,2>{TT(0), TT(0)}; let s = Array<TT,2>{TT(5), TT(6)}; loan_write(d) { |w| loan_read(s) { |q| core(array_span(w), array_span(q)) } }; unit }'''
for t in ('u8','u32'):
    w(f'copy_{t}_plain',C.replace('PRE','if (n != m) { return unit; } else { unit };').replace('BODY','').replace('TT',t))
    w(f'copy_{t}_each',C.replace('PRE','').replace('BODY','if (i >= m) { return unit; } else { unit };').replace('TT',t))
    w(f'copy_{t}_unch',C.replace('PRE','assert(n == m);').replace('BODY','').replace('TT',t))
    w(f'copy_{t}_unch_i',C.replace('PRE','').replace('BODY','assert(i < m);').replace('TT',t))
F='''fn core(dst: span<write,TT>, x: TT) -> unit { let n = len(dst);
    loop (i = usize(0)) { if (i < n) { store(element(dst, i), x); continue(i + usize(1)); } else { return unit; } }
}
fn main() -> unit { let d = Array<TT,2>{TT(0), TT(0)}; loan_write(d) { |w| core(array_span(w), TT(7)) }; unit }'''
for t in ('u8','u32'): w(f'fill_{t}_plain',F.replace('TT',t))
H='''fn fill(dst: span<write,u32>, x: u32) -> u32 { let n = len(dst);
    loop (i = usize(0)) { if (i < n) { store(element(dst, i), x); continue(i + usize(1)); } else { return x; } }
}
fn core(n: usize, x: u32) -> u32 {
    match try_heap_array<u32>(n) { None => { u32(0) }, Some(b) => { let r = loan_write(b) { |w| fill(array_span(w), x) }; release_heap(b); r } }
}
fn main() -> unit { let r = core(usize(4), u32(3)); assert(r == u32(3)); unit }'''
w('alloc_plain',H)
def f(n,sig,body,call,chk): w(n,f"fn core({sig} {{ {body} }}\nfn main() -> unit {{ let r = core({call}); {chk} unit }}")
f('add_u32_unch','a: u32, b: u32) -> u32','let r = u32(4294967295) - b; assert(a <= r); a + b','u32(1), u32(2)','assert(r == u32(3));')
f('add_u32_direct','a: u32, b: u32) -> u32','assert(a <= u32(4294967295) - b); a + b','u32(1), u32(2)','assert(r == u32(3));')
f('u32_to_m32','a: u32) -> m32','m32(a)','u32(1)','')
f('m32_to_u32','a: m32) -> u32','u32(a)','m32(1)','')
f('narrow_plain','a: u32) -> u8','if (a > u32(255)) { u8(0) } else { u8(a) }','u32(1)','')
f('narrow_unch','a: u32) -> u8','assert(a <= u32(255)); u8(a)','u32(1)','')
f('narrow_trunc','a: u32) -> u8','let l = a % u32(256); u8(l)','u32(1)','')
f('widen','a: u8, b: usize) -> usize','assert(b < usize(1000)); usize(a) + b','u8(1), usize(2)','')
f('or_bits','a: u32, b: u32) -> u32','a | b','u32(1), u32(2)','')
f('wrap_u32','a: u32, b: u32) -> u32','let x = u64(a) + u64(b); let y = x % u64(4294967296); u32(y)','u32(1), u32(2)','')
f('i2u','a: i32) -> u32','assert(a >= i32(0)); u32(a)','i32(1)','')
f('unreach','a: u32) -> u32','if (a < u32(3)) { a } else { assert(false); u32(0) }','u32(1)','')
L='''struct Node { next: Option<ptr<Node>>, v: u32 }
fn core(p: ptr<Node>, s: ref<read,LifetimeDomain>) -> u32 { let r = OP ref_from_ptr(read, p, s); read(r@v) }
fn main() -> unit { unit }'''
w('unref_plain',L.replace('OP ','')); w('unref_unch',L.replace('OP','unchecked'))
f('add_u32_plain','a: u32, b: u32) -> u32','let r = u32(4294967295) - b; if (a > r) { u32(0) } else { a + b }','u32(1), u32(2)','assert(r == u32(3));')
f('add_i32_unch','a: i32, b: i32) -> i32','assert(b >= i32(0)); let r = i32(2147483647) - b; assert(a <= r); a + b','i32(1), i32(2)','')
f('mul_u32_unch','a: u32, b: u32) -> u32','assert(b != u32(0)); let r = u32(4294967295) / b; assert(a <= r); a * b','u32(3), u32(2)','')
f('mul_u32_wide','a: u32, b: u32) -> u32','let y = u64(a) * u64(b); assert(y <= u64(4294967295)); u32(y)','u32(3), u32(2)','')
f('mul_usize_unch','a: usize, b: usize) -> usize','assert(b != usize(0)); let r = usize(18446744073709551615) / b; assert(a <= r); a * b','usize(3), usize(2)','')
f('mulwrap_u32','a: u32, b: u32) -> u32','let x = u64(a) * u64(b); let y = x % u64(4294967296); u32(y)','u32(1), u32(2)','')
f('wrap_m32','a: m32, b: m32) -> m32','(a * m32(16777619)) + b','m32(1), m32(2)','')
f('m32_only_mul','a: m32, b: m32) -> m32','a * b','m32(1), m32(2)','')
f('shift_paren','a: u32) -> u32','a << usize(3)','u32(1)','')
f('shr','a: u32) -> u32','a >> usize(3)','u32(1)','')
f('shl_mul','a: u32) -> u32','assert(a < u32(1000)); a * u32(8)','u32(1)','')
f('and_mask','a: u32) -> u32','a % u32(16)','u32(1)','')
f('usize_to_u32','a: usize) -> u32','assert(a <= usize(4294967295)); u32(a)','usize(1)','')
f('i32_to_i64','a: i32) -> i64','i64(a)','i32(1)','')
f('u32bits_to_i32','a: u32) -> i32','if (a <= u32(2147483647)) { i32(a) } else { let b = a - u32(2147483648); let c = i32(b); c + i32(-2147483648) }','u32(1)','')
f('reint','a: u32) -> i32','reinterpret_bits<i32>(a)','u32(1)','')
f('rem_i32','a: i32, b: i32) -> i32','assert(b > i32(0)); a / b','i32(1), i32(2)','')
f('byte_assert','a: u8) -> byte','byte(a)','u8(1)','')
f('len_direct','a: u8) -> usize','let c = Array<u8,2>{a, a}; loan_read(c) { |r| let s = array_span(r); assert(a < u8(2)); let k = len(s); assert(usize(1) < k); k }','u8(1)','')
T='''fn core(s: span<read,u32>, ix: span<read,u32>) -> u64 {
    let n = len(ix); let k = len(s);
    loop (i = usize(0), t = u64(0)) { if (i < n) { let j = usize(read(element(ix, i))); CHK let x = u64(read(element(s, j))); ACC continue(i + usize(1), u); } else { return t; } }
}
fn main() -> unit { let d = Array<u32,2>{u32(5), u32(6)}; let s = Array<u32,2>{u32(1), u32(0)}; let r = loan_read(d) { |w| loan_read(s) { |q| core(array_span(w), array_span(q)) } }; unit }'''
w('gather_plain',T.replace('CHK','if (j >= k) { return t; } else { unit };').replace('ACC','let r = u64(18446744073709551615) - x; if (t > r) { return t; } else { unit }; let u = t + x;'))
w('gather_unch',T.replace('CHK','assert(j < k);').replace('ACC','let r = u64(18446744073709551615) - x; assert(t <= r); let u = t + x;'))
W='''struct Node { next: Option<ptr<Node>>, v: u32 }
fn core(h: Option<ptr<Node>>, s: ref<read,LifetimeDomain>) -> u32 {
  loop (c = h, t = u32(0)) { match c { None => { return t; }, Some(p) => { let r = ref_from_ptr(read, p, s); let n = read(r@next); let v = read(r@v); continue(n, v); } } }
}
MAIN'''
w('walk_plain',W.replace('MAIN','fn main() -> unit { unit }'))
f('shl_v','a: u32, n: usize) -> u32','assert(n < usize(32)); a << n','u32(1), usize(2)','')
f('shr_v','a: u32, n: usize) -> u32','assert(n < usize(32)); a >> n','u32(1), usize(2)','')
f('shl_ns','a: u32) -> u32','a<<usize(3)','u32(1)','')
f('usize_shr','a: usize) -> usize','a >> usize(3)','usize(8)','')
f('u8_to_byte','a: u8) -> byte','byte(a)','u8(1)','')
f('sub_unch','a: usize, b: usize) -> usize','assert(b <= a); a - b','usize(3), usize(2)','')
f('add3_unch','a: usize, b: usize) -> usize','let r = usize(18446744073709551615) - b; assert(a <= r); a + b','usize(3), usize(2)','')
f('i64_add_rng','a: i64, b: i64) -> i64','assert(a <= i64(1000000)); assert(a >= i64(-1000000)); assert(b <= i64(1000000)); assert(b >= i64(-1000000)); a * b','i64(3), i64(2)','')
f('i32_add_wide','a: i32, b: i32) -> i32','let x = i64(a) + i64(b); assert(x <= i64(2147483647)); assert(x >= i64(-2147483648)); i32(x)','i32(3), i32(2)','')
f('i32_mul_wide','a: i32, b: i32) -> i32','let x = i64(a) * i64(b); assert(x <= i64(2147483647)); assert(x >= i64(-2147483648)); i32(x)','i32(3), i32(2)','')
f('u64_mul','a: u64, b: u64) -> u64','assert(b != u64(0)); let r = u64(18446744073709551615) / b; assert(a <= r); a * b','u64(3), u64(2)','')
f('i64_add_gen','a: i64, b: i64) -> i64','if (b >= i64(0)) { let r = i64(9223372036854775807) - b; assert(a <= r); a + b } else { i64(0) }','i64(3), i64(2)','')
f('assert_len_hidden','a: usize) -> usize','assert(false); a','usize(3)','')
f('raw_arr','a: u8) -> unit','''match try_allocate_one<Array<u8,8>>() { None => { unit }, Some(b) => { let OneBacking { allocation, raw } = b;
  let raw2 = raw; loan_write(raw2) { |w| loop (i = usize(0)) { if (i < usize(8)) { storage_write_byte(w, i, byte(7)); continue(i + usize(1)); } else { break unit; } } }; deallocate(allocation, raw2) } }''','u8(1)','')
Q='''fn core(n: usize, x: u32) -> u32 { match try_heap_array<u32>(n) { None => { u32(0) }, Some(b) => { release_heap(b); x } } }
fn main() -> unit { let r = core(usize(4), u32(3)); unit }'''
w('alloc_only',Q)
w('hash_plain','''fn core(s: span<read,u8>) -> u32 { let n = len(s);
    loop (i = usize(0), h = u32(0)) { if (i < n) { let x = u64(h) * u64(16777619); let y = x + u64(read(element(s, i))); let z = y % u64(4294967296); continue(i + usize(1), u32(z)); } else { return h; } }
}
fn main() -> unit { let a = Array<u8,2>{u8(3), u8(4)}; let r = loan_read(a) { |p| core(array_span(p)) }; unit }''')
w('sum32_unch','''fn core(s: span<read,i32>) -> i32 { let n = len(s);
    loop (i = usize(0), h = i32(0)) { if (i < n) { let x = i64(h) + i64(read(element(s, i))); assert(x <= i64(2147483647)); assert(x >= i64(-2147483648)); continue(i + usize(1), i32(x)); } else { return h; } }
}
fn main() -> unit { let a = Array<i32,2>{i32(3), i32(4)}; let r = loan_read(a) { |p| core(array_span(p)) }; unit }''')
for t in ('i8','i16','i32','i64','u8','u16','u32','u64'):
    for o,nm in (('/','div'),('%','rem')):
        z='' if t[0]=='u' or o=='%' else f' if (b == {t}(-1)) {{ return {t}(0); }} else {{ unit }};'
        f(f'{nm}_{t}',f'a: {t}, b: {t}) -> {t}',f'assert(b != {t}(0));{z} a {o} b',f'{t}(1), {t}(2)','')
E1='''fn core(d: span<write,TT>, a: span<read,TT>, b: span<read,TT>) -> unit { let n = len(d); let m = len(a); let k = len(b); assert(n == m); assert(n == k);
    loop (i = usize(0)) { if (i < n) { let x = read(element(a, i)); let y = read(element(b, i)); BODY continue(i + usize(1)); } else { return unit; } }
}
fn main() -> unit { let p = Array<TT,2>{TT(0), TT(0)}; let q = Array<TT,2>{TT(5), TT(6)}; loan_write(p) { |w| loan_read(q) { |r| core(array_span(w), array_span(r), array_span(r)) } }; unit }'''
def e(n,t,b): w('el_'+n,E1.replace('BODY',b).replace('TT',t))
S='store(element(d, i), %s);'
e('div','i32','assert(y != i32(0)); if (y == i32(-1)) { return unit; } else { unit }; let z = x / y; '+S%'z')
e('rem_u32','u32','assert(y != u32(0)); let z = x % y; '+S%'z')
e('shr','u32','let z = x >> usize(3); '+S%'z')
e('add_i32','i32','let v = i64(x) + i64(y); assert(v <= i64(2147483647)); assert(v >= i64(-2147483648)); '+S%'i32(v)')
e('mul_u32','u32','let v = u64(x) * u64(y); assert(v <= u64(4294967295)); '+S%'u32(v)')
e('max_i32','i32','let z = if (x < y) { y } else { x }; '+S%'z')
e('avg_u8','u8','let v = u32(x) + u32(y); let h = v / u32(2); assert(h <= u32(255)); '+S%'u8(h)')
e('rem_i32','i32','assert(y > i32(0)); let z = x % y; '+S%'z')
e('rem_plain','u32','if (y == u32(0)) { return unit; } else { unit }; let z = x % y; '+S%'z')
