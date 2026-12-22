"""Variant, reference and resource facts through each carrier. n-* must be rejected."""
import os, sys
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
T = 'struct P { a: u8, b: u8 }\nsum S { A, B(u8) }\n'
TWO = 'fn two(c: bool, r: ref<read,u8>, q: ref<read,u8>) -> u8 { let k = if (c) { r } else { q }; read(k) }\n'
F = ('fn get(r: ref<read,u8>) -> u8 { read(r) }\nfn put(r: ref<write,u8>, v: u8) -> unit { store(r, v); unit }\n'
     'fn mk(c: bool) -> S { if (c) { S::B(u8(3)) } else { S::A } }\nfn b3() -> S { S::B(u8(3)) }\n')
def out(n, body, pre=T, sig='c: bool', args='(true)', post='assert(o == u8(3)); '):
    open(f'{D}/{n}.nl', 'w').write(pre + F + f'fn f({sig}) -> u8 {{ {body} }}\nfn main() -> unit {{ let o = f{args}; {post}unit }}\n')
M = 'match s { A => { u8(0) }, B(v) => { v } }'
# variant: is the tag/payload still there after the carrier? (observed by the payload's own use)
V = {
 'let': 'let s = S::B(u8(3)); let t = s; let s = t; ' , 'if-same': 'let s = if (c) { S::B(u8(3)) } else { S::B(u8(4)) }; ',
 'if-diff': 'let s = if (c) { S::B(u8(3)) } else { S::A }; ', 'call': 'let s = mk(c); ', 'call-one': 'let s = b3(); ',
 'match': 'let z = mk(c); let s = match z { A => { S::A }, B(q) => { S::B(q) } }; ',
 'store': 'let s = S::A; loan_write(s) { |r| store(r, S::B(u8(3))) }; ',
 'loop-break': 'let s = loop (n = u8(0)) { if (n < u8(2)) { continue(n + u8(1)); } else { break S::B(u8(3)); } }; ',
 'loop-carry': 'let s = loop (z = S::A, n = u8(0)) { if (n < u8(2)) { continue(S::B(u8(3)), n + u8(1)); } else { break z; } }; ',
}
for k, b in V.items():
    b = b.replace('let t = s; let s = t; ', '')
    out('v-' + k, b + M)
    out('v-' + k + '-borrow', b + 'loan_read(s) { |r| match r { A => { u8(0) }, B(p) => { read(p) } } }')
    out('v-' + k + '-write', b + 'loan_write(s) { |r| match r { A => { unit }, B(p) => { store(p, u8(3)) } } }; ' + M)
out('v-twice', 'let s = mk(c); let x = ' + M + '; let y = ' + M + '; if (x < y) { u8(0) } else { x }')
out('v-inner', 'let s = mk(c); match s { A => { u8(0) }, B(v) => { match s { A => { u8(9) }, B(w) => { w } } } }')
# only the known tag proves the A arm dead: 9/0 there would be an error if reached
for k in ('let', 'if-same', 'call-one', 'loop-break', 'if-diff'):
    out('v-dead-' + k, V[k].replace('let t = s; let s = t; ', '') + 'match s { A => { let z = u8(0); u8(9) / z }, B(v) => { v } }')
# reference
R = 'let x = u8(3); let y = u8(4); '
out('r-let', R + 'loan_read(x) { |r| let q = r; read(q) }')
out('r-call', R + 'loan_read(x) { |r| get(r) }')
out('r-if-same', R + 'loan_read(x) { |r| let q = if (c) { r } else { r }; read(q) }')
out('r-if-diff', R + 'loan_read(x) { |r| loan_read(y) { |s| let q = if (c) { r } else { s }; read(q) } }')
out('r-if-diff-call', R + 'loan_read(x) { |r| loan_read(y) { |s| let q = if (c) { r } else { s }; get(q) } }')
out('r-if-formal', R + 'loan_read(x) { |r| loan_read(y) { |s| two(c, r, s) } }', T + TWO)
out('r-if-field', 'let p = P { a: u8(3), b: u8(4) }; loan_read(p) { |r| let q = if (c) { r@a } else { r@b }; read(q) }')
out('r-if-write', 'let x = u8(9); let y = u8(4); loan_write(x) { |r| loan_write(y) { |s| let q = if (c) { r } else { s }; store(q, u8(3)) } }; x')
out('r-if-write-call', 'let x = u8(9); let y = u8(4); loan_write(x) { |r| loan_write(y) { |s| let q = if (c) { r } else { s }; put(q, u8(3)) } }; x')
out('r-arms-write', 'let x = u8(9); let y = u8(4); loan_write(x) { |r| loan_write(y) { |s| if (c) { store(r, u8(3)) } else { store(s, u8(3)) } } }; x')
out('r-if-struct', 'let x = P { a: u8(3), b: u8(4) }; let y = x; loan_read(x) { |r| loan_read(y) { |s| let q = if (c) { r } else { s }; let g = read(q); g@a } }')
out('r-if-array', 'let x = Array<u8,2>{u8(3), u8(4)}; let y = x; loan_read(x) { |r| loan_read(y) { |s| let q = if (c) { r } else { s }; read(array_element(q, usize(0))) } }')
out('r-match-diff', R + 'let t = mk(c); loan_read(x) { |r| loan_read(y) { |s| let q = match t { A => { s }, B(v) => { r } }; read(q) } }')
out('r-loop-around', R + 'loan_read(x) { |r| loop (n = u8(0)) { if (n < u8(2)) { let z = read(r); continue(n + u8(1)); } else { break read(r); } } }')
out('r-loop-carry', R + 'loan_read(x) { |r| loop (q = r, n = u8(0)) { if (n < u8(2)) { continue(q, n + u8(1)); } else { break read(q); } } }')
out('r-payload', 'let s = mk(c); loan_read(s) { |r| match r { A => { u8(0) }, B(p) => { get(p) } } }')
out('r-payload-two', 'let s = mk(c); loan_write(s) { |r| match r { A => { unit }, B(p) => { store(p, u8(5)); store(p, u8(3)) } } }; ' + M)
out('r-n-payload-stale', 'let s = mk(c); loan_write(s) { |r| match r { A => { u8(0) }, B(p) => { store(r, S::A); read(p) } } }')
out('r-n-escape', R + 'let q = loan_read(x) { |r| r }; read(q)')
# a plain ref is not exclusive: the reader sees the write, and an old value of the place is no longer a fact
out('r-alias-write', 'let x = u8(9); loan_read(x) { |r| loan_write(x) { |w| store(w, u8(3)) }; read(r) }')
out('r-n-alias-stale', 'let x = u8(3); loan_read(x) { |r| let v = read(r); assert(v < u8(4)); loan_write(x) { |w| store(w, u8(250)) }; read(r) + u8(10) }')
out('r-n-alias-stale-call', 'let x = u8(3); loan_read(x) { |r| loan_write(x) { |w| put(w, u8(250)) }; read(r) + u8(10) }')
# resource: one Cell; {A} what holds it between acquisition and release
G = 'struct C { v: u8, w: u8 }\nsum S { A, B(u8) }\n'
FIN = '(p: ptr<C>, al: Allocation, life: LifetimeDomain) -> unit { let e = loan_exclusive_read(life) { |z| destroy(p, z) }; let raw = erase_slot<C>(e); finalize_domain(life); deallocate(al, raw); unit }\n'
OPEN = 'let OneBacking { allocation, raw } = g; let al = allocation; let e = into_slot<C>(raw); let life = lifetime_domain(); let p = loan_read(life) { |k| initialize(e, C { v: u8(3), w: u8(4) }, k) }; '
RD = 'let o = loan_read(life) { |k| let r = ref_from_ptr(read, p, k); read(r@v) }; '
END = 'let e2 = loan_exclusive_read(life) { |z| destroy(p, z) }; let raw2 = erase_slot<C>(e2); finalize_domain(life); deallocate(al, raw2); '
def res(n, mid, end=END, extra=''):
    out('s-' + n, 'match try_allocate_one<C>() { None => { u8(3) }, Some(g) => { ' + OPEN + mid + end + 'o }, }', G + extra)
ST = 'loan_read(life) { |k| let r = ref_from_ptr(write, p, k); store(r@v, u8(3)) }'
res('plain', RD); res('move', 'let life2 = life; let life = life2; '.replace('let life = life2; ', '') + RD.replace('(life)', '(life2)'), END.replace('life', 'life2'))
res('ptr-copy', RD + 'let q = p; ', END.replace('(p,', '(q,'))
res('ptr-if-two-calls', 'let q = if (c) { p } else { p }; ' + RD.replace(' p,', ' q,') + RD.replace(' p,', ' q,').replace('let o', 'let o3'))
res('ptr-if-unused', 'let q = if (c) { p } else { p }; ' + RD)
res('ptr-if', 'let q = if (c) { p } else { p }; ' + RD.replace(' p,', ' q,'))
res('if-write', 'if (c) { ' + ST + ' } else { unit }; ' + RD)
res('match-write', 'let t = u8(1); let s = if (c) { Option<u8>::Some(t) } else { Option<u8>::None }; match s { None => { unit }, Some(q) => { ' + ST + ' } }; ' + RD)
res('loop-read', 'let j = loop (n = u8(0)) { if (n < u8(2)) { let o = loan_read(life) { |k| let r = ref_from_ptr(read, p, k); read(r@v) }; continue(n + u8(1)); } else { break n; } }; ' + RD)
res('loop-write', 'let j = loop (n = u8(0)) { if (n < u8(2)) { ' + ST + '; continue(n + u8(1)); } else { break n; } }; ' + RD)
res('fn-read', RD.replace('read(r@v)', 'get(r@v)')); res('fn-write', ST.replace('store(', 'put(') + '; ' + RD)
res('fn-close', RD, 'shut(p, al, life); ', 'fn shut' + FIN)
res('if-close', RD, 'if (c) { ' + END + 'unit } else { ' + END + 'unit }; ')
res('match-close', RD, 'let s = if (c) { Option<u8>::Some(o) } else { Option<u8>::None }; match s { None => { ' + END + 'unit }, Some(q) => { ' + END + 'unit } }; ')
res('loop-close', RD, 'loop (n = u8(0)) { if (n < u8(2)) { continue(n + u8(1)); } else { ' + END + 'break unit; } }; ')
res('early-close', RD + 'if (c) { ' + END + 'return o; } else { unit }; ')
res('struct', RD, '', 'struct H { p: ptr<C>, al: Allocation }\n')
res('n-leak', RD, ''); res('n-leak-arm', RD, 'if (c) { ' + END + 'unit } else { unit }; ')
res('n-after', '', END + RD); res('n-twice', RD, END + 'finalize_domain(life); ')
FN = 'fn open() -> Option<OneBacking> { try_allocate_one<C>() }\n'
out('s-fn-open', 'match open() { None => { u8(3) }, Some(g) => { ' + OPEN + RD + END + 'o }, }', G + FN)
out('s-loop-alloc', 'loop (n = u8(0)) { if (n < u8(2)) { match try_allocate_one<C>() { None => { unit }, Some(g) => { ' + OPEN + RD + END + 'unit }, }; continue(n + u8(1)); } else { break u8(3); } }', G)
out('s-alloc-let', 'let m = try_allocate_one<C>(); match m { None => { u8(3) }, Some(g) => { ' + OPEN + RD + END + 'o }, }', G)
out('s-two-seq', ('let a = match try_allocate_one<C>() { None => { u8(3) }, Some(g) => { ' + OPEN + RD + END + 'o }, }; ') + 'match try_allocate_one<C>() { None => { a }, Some(g) => { ' + OPEN + RD + END + 'o }, }', G)
