b='/tmp/w/adv/advisor-probes/compiler-677dd17f/new-programs/%s/c04_choose_by_value.nl'
pre={d:(lambda s:s[:s.index('fn f(a')])(open(b%d).read()) for d in('own','heap')}
O='let a = open_letter(u8(5)); let b = open_letter(u8(6)); '
C='let c = open_letter(u8(7)); '
AB=lambda c:'if (%s) { let x = close_letter(b); a } else { let y = close_letter(a); b }'%c
M='fn main() -> unit { let n = f(u8(1)); let m = f(u8(7)); assert(n <= u8(9)); assert(m <= u8(9)) }'
F=lambda body:'fn f(i: u8) -> u8 { '+body+' }\n'+M
K='sum Kept { Lost, Held(Claim), }\n'
D={
'a01_or':F(O+'let k = '+AB('i < u8(3) || i == u8(7)')+'; close_letter(k)'),
'a02_not':F(O+'let p = i < u8(3); let k = '+AB('!p')+'; close_letter(k)'),
'a03_and_or':F(O+'let k = '+AB('i < u8(9) && (i == u8(1) || i == u8(2))')+'; close_letter(k)'),
'a04_cond_call':'fn small(i: u8) -> bool { i < u8(3) }\n'+F(O+'let k = '+AB('small(i)')+'; close_letter(k)'),
'a05_cond_call_and':'fn small(i: u8) -> bool { i < u8(3) }\n'+F(O+'let k = '+AB('small(i) && i == u8(1)')+'; close_letter(k)'),
'b01_one_of_three_inline':F(O+C+'let k = if (i < u8(3)) { let x = close_letter(b); let y = close_letter(c); a } else { if (i < u8(5)) { let x = close_letter(a); let y = close_letter(c); b } else { let x = close_letter(a); let y = close_letter(b); c } }; close_letter(k)'),
'b02_choose_twice':F(O+C+'let k = '+AB('i < u8(3)')+'; let m = if (i == u8(1)) { let x = close_letter(c); k } else { let x = close_letter(k); c }; close_letter(m)'),
'b03_choose_twice_same_cond':F(O+C+'let p = i < u8(3); let k = '+AB('p')+'; let m = if (p) { let x = close_letter(c); k } else { let x = close_letter(k); c }; close_letter(m)'),
'b04_two_independent_pairs':F(O+C+'let d = open_letter(u8(8)); let k = '+AB('i < u8(3)')+'; let m = if (i == u8(7)) { let x = close_letter(c); d } else { let x = close_letter(d); c }; let r = close_letter(k); let s = close_letter(m); r'),
'b05_nested_three_deep':F(O+'let k = if (i < u8(9)) { if (i < u8(8)) { if (i < u8(3)) { let x = close_letter(b); a } else { let x = close_letter(a); b } } else { let x = close_letter(a); b } } else { let x = close_letter(b); a }; close_letter(k)'),
'c01_then_identity':'fn same(k: Cabinet) -> Cabinet { k }\n'+F(O+'let k = '+AB('i < u8(3)')+'; let m = same(k); close_letter(m)'),
'c02_then_match':F(O+'let k = '+AB('i < u8(3)')+'; match k { Vacant => { u8(0) }, Sealed(p) => { close_letter(Cabinet::Sealed(p)) }, }'),
'c03_then_rewrap':K+F(O+'let k = '+AB('i < u8(3)')+'; let h = match k { Vacant => { Kept::Lost }, Sealed(p) => { Kept::Held(p) }, }; match h { Lost => { u8(0) }, Held(p) => { close_letter(Cabinet::Sealed(p)) }, }'),
'c04_then_if_close':F(O+'let k = '+AB('i < u8(3)')+'; if (i == u8(1)) { close_letter(k) } else { let z = close_letter(k); u8(1) }'),
'c05_then_loop_then_close':F(O+'let k = '+AB('i < u8(3)')+'; let r = loop (j = u8(0)) { if (j < u8(4)) { continue(j + u8(1)); } else { break j; } }; close_letter(k)'),
'c06_then_early_return':F(O+'let k = '+AB('i < u8(3)')+'; if (i == u8(1)) { return close_letter(k); } else { unit }; close_letter(k)'),
'c07_then_open_more':F(O+'let k = '+AB('i < u8(3)')+'; let c = open_letter(u8(7)); let r = close_letter(k); let s = close_letter(c); s'),
'c08_direct_argument':F(O+'close_letter('+AB('i < u8(3)')+')'),
'c09_rename_twice':F(O+'let k = '+AB('i < u8(3)')+'; let m = k; let q = m; close_letter(q)'),
'd01_in_loop_body':F('loop (j = u8(0)) { if (j < u8(3)) { '+O+'let k = '+AB('j == i')+'; let r = close_letter(k); continue(j + u8(1)); } else { break j; } }'),
'd02_in_match_arm':F('match open_letter(u8(4)) { Vacant => { u8(0) }, Sealed(p) => { let a = Cabinet::Sealed(p); let b = open_letter(u8(6)); let k = '+AB('i < u8(3)')+'; close_letter(k) }, }'),
'd03_in_if_arm':F('if (i < u8(9)) { '+O+'let k = '+AB('i < u8(3)')+'; close_letter(k) } else { u8(2) }'),
'd04_loop_return_chosen':'fn g(i: u8) -> Cabinet { loop (j = u8(0)) { if (j < u8(3)) { match open_letter(j) { Vacant => { continue(j + u8(1)); }, Sealed(p) => { if (j == i) { return Cabinet::Sealed(p); } else { let x = close_letter(Cabinet::Sealed(p)); continue(j + u8(1)); } }, } } else { break Cabinet::Vacant; } } }\n'+F('close_letter(g(i))'),
'd05_carry_then_choose':F('let a = open_letter(u8(5)); let k = loop (c = a, j = u8(0)) { if (j < u8(3)) { continue(c, j + u8(1)); } else { break c; } }; let b = open_letter(u8(6)); let m = if (i < u8(3)) { let x = close_letter(b); k } else { let x = close_letter(k); b }; close_letter(m)'),
'd06_carry_replace':F('let a = open_letter(u8(5)); let k = loop (c = a, j = u8(0)) { if (j < u8(3)) { let x = close_letter(c); continue(open_letter(j), j + u8(1)); } else { break c; } }; close_letter(k)'),
'e01_return_chosen_param_local':'fn g(a: Cabinet, i: u8) -> Cabinet { let b = open_letter(u8(6)); let k = '+AB('i < u8(3)')+'; k }\n'+F('let r = g(open_letter(u8(5)), i); close_letter(r)'),
'e02_chain_two_functions':'fn g(a: Cabinet, b: Cabinet, i: u8) -> Cabinet { let k = '+AB('i < u8(3)')+'; k }\n'+F(O+C+'let k = g(a, b, i); let m = g(k, c, i); close_letter(m)'),
'e03_open_in_arm':F('let a = open_letter(u8(5)); let k = if (i < u8(3)) { a } else { let x = close_letter(a); open_letter(u8(6)) }; close_letter(k)'),
'e04_open_in_both_arms':F('let k = if (i < u8(3)) { open_letter(u8(5)) } else { open_letter(u8(6)) }; close_letter(k)'),
'e05_vacant_or_owner':F('let a = open_letter(u8(5)); let k = if (i < u8(3)) { a } else { let x = close_letter(a); Cabinet::Vacant }; close_letter(k)'),
'e06_statement_if_close_one':F(O+'let r = if (i < u8(3)) { let x = close_letter(a); let y = close_letter(b); x } else { let y = close_letter(b); let x = close_letter(a); y }; r'),
'z01_BAD_leak_other':F(O+'let k = if (i < u8(3)) { a } else { let y = close_letter(a); b }; close_letter(k)'),
'z02_BAD_use_other_after':F(O+'let k = '+AB('i < u8(3)')+'; let z = close_letter(a); close_letter(k)'),
'z03_BAD_close_twice':F(O+'let k = '+AB('i < u8(3)')+'; let z = close_letter(k); close_letter(k)'),
'z04_BAD_drop_chosen':F(O+'let k = '+AB('i < u8(3)')+'; u8(1)'),
'z05_BAD_nested_leak':F(O+'let k = if (i < u8(9)) { if (i < u8(3)) { let x = close_letter(b); a } else { b } } else { let x = close_letter(b); a }; close_letter(k)'),
'z06_BAD_loop_drops':F('loop (j = u8(0)) { if (j < u8(3)) { '+O+'let k = '+AB('j == i')+'; continue(j + u8(1)); } else { break j; } }'),
'z07_BAD_replace_no_close':F('let a = open_letter(u8(5)); let k = loop (c = a, j = u8(0)) { if (j < u8(3)) { continue(open_letter(j), j + u8(1)); } else { break c; } }; close_letter(k)'),
}
for n,s in D.items():
    for d in pre: open(f'/tmp/w/n31/{d}/{n}.nl','w').write(pre[d]+s+'\n')
