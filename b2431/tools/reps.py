"""Reduced representatives of the 351 and 99. Each `-ok` twin differs only in how the fact travels."""
import os, sys
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
S = 'sum S { A, B(bool) }\n'
def u8(n, body, pre=''):
    open(f'{D}/{n}.nl', 'w').write(pre + f'fn f(x: u8) -> u8 {{ {body} }}\nfn main() -> unit {{ let a = f(u8(3)); let b = f(u8(200)); assert(a == u8(249)); assert(b == u8(0)); unit }}\n')
T, E = '{ x + u8(246) }', '{ u8(0) }'
u8('a0-ok', f'if (x < u8(10)) {T} else {E}')
u8('a1-ok-let', f'let c = x < u8(10); if (c) {T} else {E}')
u8('a2-join', f'let c = if (x < u8(10)) {{ true }} else {{ false }}; if (c) {T} else {E}')
u8('a3-return', f'if (small(x)) {T} else {E}', 'fn small(x: u8) -> bool { x < u8(10) }\n')
u8('a4-payload', f'match S::B(x < u8(10)) {{ A => {E}, B(c) => {{ if (c) {T} else {E} }} }}', S)
Y = 'sum Y { No, Yes }\n'
u8('a5-arm', f'let s = if (x < u8(10)) {{ Y::Yes }} else {{ Y::No }}; match s {{ No => {E}, Yes => {T} }}', Y)
u8('a6-arm-retest-ok', f'let s = if (x < u8(10)) {{ Y::Yes }} else {{ Y::No }}; match s {{ No => {E}, Yes => {{ if (x < u8(10)) {T} else {E} }} }}', Y)
L = 'struct P { a: u8, b: u8 }\nfn main() -> unit { let p = P { a: u8(1), b: u8(2) }; let r = loop (n = usize(0)) { if (%s) { let old = loan_write(p@a) { |w| replace(w, u8(5)) }; continue(n + usize(1)); } else { break n; } }; %sunit }\n'
def lp(n, t): open(f'{D}/{n}.nl', 'w').write(t)
lp('b0-loop-shape-ok', L % ('n < usize(2)', '')); lp('b1-loop-block', L % ('{ let c = n < usize(2); c }', '')); lp('b2-loop-c17', L % ('n < usize(2)', 'assert(r == usize(2)); '))
J = 'struct P { a: u8, b: u8 }\nfn main() -> unit { let p = P { a: u8(1), b: u8(2) }; let r = loop (n = usize(6)) { if (%s) { continue(usize(7)); } else { let old = loan_write(p@a) { |w| replace(w, u8(5)) }; break old; } }; unit }\n'
lp('b3-join-shape-ok', J % 'n < usize(7)'); lp('b4-join-block', J % '{ let c = n < usize(7); c }')
Q = 'fn wire(p: usize) -> usize { if (%s) { let q = p + usize(1); q } else { p } }\nfn main() -> unit { let size = wire(usize(5)); assert(size == usize(6)); unit }\n'
lp('c0-guarded-c17', Q % 'p < usize(10)')
lp('c1-guarded-ok', (Q % 'k < usize(10)').replace('{ if', '{ let k = p; if').replace('p + usize', 'k + usize'))
C = 'fn small(x: usize) -> u8 { %s }\nfn main() -> unit { let v = small(usize(255)); assert(v == u8(255)); unit }\n'
V = 'if (x < usize(256)) { u8(x) } else { u8(0) }'
lp('d0-convert-in-loan', C % ('let z = u8(1); loan_read(z) { |r| ' + V + ' }')); lp('d1-convert-outside-ok', C % V)
H = 'sum Y { No, Yes }\nfn half(n: u8, d: u8) -> u8 { let s = if (d == u8(0)) { Y::Yes } else { Y::No }; match s { Yes => { n }, No => { n / d } } }\nfn main() -> unit { let a = half(u8(6), u8(2)); let b = half(u8(6), u8(0)); assert(a == u8(3)); assert(b == u8(6)); unit }\n'
lp('e0-arm-divisor', H)
O = 'sum Y { No, Yes }\nfn wide(n: u16) -> u8 { let s = if (n < u16(256)) { Y::Yes } else { Y::No }; match s { No => { u8(0) }, Yes => { u8(n) } } }\nfn main() -> unit { let a = wide(u16(300)); assert(a == u8(0)); unit }\n'
lp('e1-arm-concrete-semantic', O)
