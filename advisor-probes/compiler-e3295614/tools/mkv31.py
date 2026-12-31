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
D={
'e1_mixed_tail':G('let b = open_letter(u8(6)); '+AB('i < u8(3)')),
'e2_mixed_let':G('let b = open_letter(u8(6)); let k = '+AB('i < u8(3)')+'; k'),
'e3_mixed_open_in_arm':G('if (i < u8(3)) { a } else { let x = close_letter(a); open_letter(u8(6)) }'),
'e4_mixed_close_inside':'fn g(a: Cabinet, i: u8) -> u8 { let b = open_letter(u8(6)); let k = '+AB('i < u8(3)')+'; close_letter(k) }\n'+F('g(open_letter(u8(5)), i)'),
'e5_mixed_via_helper':'fn ch(a: Cabinet, b: Cabinet, i: u8) -> Cabinet { '+AB('i < u8(3)')+' }\n'+G('ch(a, open_letter(u8(6)), i)'),
'e6_mixed_or_vacant':G('if (i < u8(3)) { a } else { let x = close_letter(a); Cabinet::Vacant }'),
'e7_replace_unconditional':G('let x = close_letter(a); open_letter(u8(6))'),
'e8_mixed_main_inline':G('let b = open_letter(u8(6)); if (i < u8(3)) { let x = close_letter(b); a } else { let y = close_letter(a); b }').replace('let r = g(open_letter(u8(5)), i); close_letter(r)','let q = open_letter(u8(5)); let r = g(q, i); close_letter(r)'),
'd1_loop_choice_const':L(O+'let k = '+AB('i < u8(3)')+'; let r = close_letter(k);'),
'd2_loop_choice_j':L(O+'let k = '+AB('j == i')+'; let r = close_letter(k);'),
'd3_loop_no_choice':L(O+'let x = close_letter(b); let r = close_letter(a);'),
'd4_loop_choice_via_helper':'fn ch(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { '+AB('p')+' }\n'+L(O+'let k = ch(a, b, j == i); let r = close_letter(k);'),
'd5_loop_whole_step_in_fn':'fn step(j: u8, i: u8) -> u8 { '+O+'let k = '+AB('j == i')+'; close_letter(k) }\n'+L('let r = step(j, i);'),
'd6_loop_choice_or_vacant':L('let a = open_letter(u8(5)); let k = if (j == i) { a } else { let x = close_letter(a); Cabinet::Vacant }; let r = close_letter(k);'),
}
for n,s in D.items():
    for d in pre: open(f'/tmp/w/v31/{d}/{n}.nl','w').write(pre[d]+s+'\n')

