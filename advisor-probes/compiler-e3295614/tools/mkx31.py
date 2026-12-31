b='/tmp/w/adv/advisor-probes/compiler-677dd17f/new-programs/%s/c04_choose_by_value.nl'
pre={d:(lambda s:s[:s.index('fn f(a')])(open(b%d).read()) for d in('own','heap')}
O='let a = open_letter(u8(5)); let b = open_letter(u8(6)); '
C='let c = open_letter(u8(7)); '
AB=lambda c:'if (%s) { let x = close_letter(b); a } else { let y = close_letter(a); b }'%c
M='fn main() -> unit { let n = f(u8(1)); let m = f(u8(7)); assert(n <= u8(9)); assert(m <= u8(9)) }'
F=lambda body:'fn f(i: u8) -> u8 { '+body+' }\n'+M
K='sum Kept { Lost, Held(Claim), }\n'

G=lambda body:'fn g(a: Cabinet, i: u8) -> Cabinet { '+body+' }\n'+F('let r = g(open_letter(u8(5)), i); close_letter(r)')
L=lambda body:F('loop (j = u8(0)) { if (j < u8(3)) { '+body+' continue(j + u8(1)); } else { break j; } }')

CH='fn step(j: u8, i: u8) -> u8 { '+O+'let k = '+AB('j == i')+'; close_letter(k) }\n'
CHC='fn step(j: u8, i: u8) -> u8 { '+O+'let k = '+AB('i < u8(3)')+'; close_letter(k) }\n'
TL='fn step(j: u8, i: u8) -> u8 { '+O+'close_letter('+AB('j == i')+') }\n'
HP='fn ch(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { '+AB('p')+' }\nfn step(j: u8, i: u8) -> u8 { '+O+'let k = ch(a, b, j == i); close_letter(k) }\n'
NC='fn step(j: u8, i: u8) -> u8 { '+O+'let x = close_letter(b); close_letter(a) }\n'
EC='fn step(j: u8, i: u8) -> u8 { '+O+'if (j == i) { let x = close_letter(b); close_letter(a) } else { let x = close_letter(a); close_letter(b) } }\n'
LP=lambda c:F('loop (j = u8(0)) { if (j < u8(3)) { let r = '+c+'; continue(j + u8(1)); } else { break j; } }')

Q='let q = open_letter(u8(2)); let v = close_letter(q); '
D={
'r1_unknown_inline_main':'fn main() -> unit { '+Q+O+'let k = '+AB('v == u8(2)')+'; let n = close_letter(k); assert(n <= u8(9)) }',
'r2_unknown_passed_choice':CH+'fn main() -> unit { '+Q+'let n = step(v, u8(2)); assert(n <= u8(9)) }',
'r3_unknown_bool_passed':'fn pick(p: bool) -> u8 { '+O+'let k = '+AB('p')+'; close_letter(k) }\n'+'fn main() -> unit { '+Q+'let n = pick(v == u8(2)); assert(n <= u8(9)) }',
'r4_unknown_params_choice':'fn ch(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { '+AB('p')+' }\nfn main() -> unit { '+Q+O+'let k = ch(a, b, v == u8(2)); let n = close_letter(k); assert(n <= u8(9)) }',
'r5_unknown_branch_const_call':CH+'fn main() -> unit { '+Q+'let n = if (v == u8(2)) { step(u8(1), u8(1)) } else { step(u8(1), u8(2)) }; assert(n <= u8(9)) }',
'r6_unknown_close_in_arms':EC+'fn main() -> unit { '+Q+'let n = step(v, u8(2)); assert(n <= u8(9)) }',
}
for n,s in D.items():
    for d in pre: open(f'/tmp/w/x31/{d}/{n}.nl','w').write(pre[d]+s+'\n')

