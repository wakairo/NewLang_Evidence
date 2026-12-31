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
D={
's1_loop_let':CH+LP('step(j, i)'),
's2_loop_const_actuals':CH+LP('step(u8(1), u8(1))'),
's3_loop_cond_not_loopvar':CHC+LP('step(j, i)'),
's4_loop_direct_arg':TL+LP('step(j, i)'),
's5_loop_helper_choice':HP+LP('step(j, i)'),
's6_loop_no_choice':NC+LP('step(j, i)'),
's7_loop_close_in_arms':EC+LP('step(j, i)'),
's8_no_loop_twice':CH+F('let r = step(u8(1), i); step(u8(2), i)'),
's9_in_if_arm':CH+F('if (i < u8(3)) { step(u8(1), i) } else { step(u8(2), i) }'),
't1_loop_in_main':CH+'fn main() -> unit { let n = loop (j = u8(0)) { if (j < u8(3)) { let r = step(j, u8(1)); continue(j + u8(1)); } else { break j; } }; assert(n <= u8(9)) }',
't2_recursion':CH+'fn rec(n: u8) -> u8 { if (n == u8(0)) { u8(0) } else { let r = step(n, u8(1)); rec(n - u8(1)) } }\nfn main() -> unit { let n = rec(u8(3)); assert(n <= u8(9)) }',
't3_loop_unknown_from_alloc':CH+'fn main() -> unit { let q = open_letter(u8(2)); let v = close_letter(q); let n = step(v, u8(2)); assert(n <= u8(9)) }',
}
for n,s in D.items():
    for d in pre: open(f'/tmp/w/u31/{d}/{n}.nl','w').write(pre[d]+s+'\n')

