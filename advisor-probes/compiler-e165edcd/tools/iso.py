import re
exec(open('/tmp/w/tools/mk29.py').read().split("D={")[0])
W=lambda body:'fn main() -> unit { let r = loop (i = u8(0)) { if (i < u8(3)) { '+body+' } else { break i; } }; assert(r <= u8(3)) }'
C='close_letter(Cabinet::Sealed(p))';Q='close_letter(Cabinet::Sealed(q))'
D={
'i1_inner_break':W(f'match open_letter(i) {{ Vacant => {{ continue(i + u8(1)); }}, Sealed(p) => {{ match open_letter(i) {{ Vacant => {{ let v = {C}; break i; }}, Sealed(q) => {{ let v = {C}; let w = {Q}; continue(i + u8(1)); }}, }} }}, }}'),
'i2_inner_only_continue':W(f'match open_letter(i) {{ Vacant => {{ continue(i + u8(1)); }}, Sealed(p) => {{ match open_letter(i) {{ Vacant => {{ let v = {C}; continue(i + u8(1)); }}, Sealed(q) => {{ let v = {C}; let w = {Q}; continue(i + u8(1)); }}, }} }}, }}'),
'i3_inner_value_then_continue':W(f'match open_letter(i) {{ Vacant => {{ break i; }}, Sealed(p) => {{ let k = match open_letter(i) {{ Vacant => {{ let v = {C}; v }}, Sealed(q) => {{ let v = {C}; let w = {Q}; w }}, }}; continue(i + u8(1)); }}, }}'),
'i4_two_matches_in_sequence':W(f'let a = match open_letter(i) {{ Vacant => {{ break i; }}, Sealed(p) => {{ {C} }}, }}; match open_letter(i) {{ Vacant => {{ break i; }}, Sealed(q) => {{ let w = {Q}; continue(i + u8(1)); }}, }}'),
'i5_inner_return':'fn f() -> u8 { '+W(f'match open_letter(i) {{ Vacant => {{ return u8(9); }}, Sealed(p) => {{ match open_letter(i) {{ Vacant => {{ let v = {C}; return u8(8); }}, Sealed(q) => {{ let v = {C}; let w = {Q}; continue(i + u8(1)); }}, }} }}, }}').split('{',1)[1].rsplit('assert',1)[0]+'r }\nfn main() -> unit { let r = f(); unit }',
'i6_nested_no_loop_return':f'fn f() -> u8 {{ match open_letter(u8(1)) {{ Vacant => {{ return u8(9); }}, Sealed(p) => {{ match open_letter(u8(2)) {{ Vacant => {{ let v = {C}; return u8(8); }}, Sealed(q) => {{ let v = {C}; let w = {Q}; w }}, }} }}, }} }}\nfn main() -> unit {{ let r = f(); unit }}',
'i7_if_in_owner_arm':W(f'match open_letter(i) {{ Vacant => {{ break i; }}, Sealed(p) => {{ let v = {C}; if (i == u8(1)) {{ break i; }} else {{ continue(i + u8(1)); }} }}, }}'),
}
for n,s in D.items():
    for d in pre: open(f'/tmp/w/iso/{d}/{n}.nl','w').write(pre[d]+s+'\n')
