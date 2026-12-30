exec(open('/tmp/w/mk30.py').read().split("D={")[0])
import os
F=lambda s:s
P2=', p: bool'
D={
'v1_if_then_close':'fn f(a: Cabinet, b: Cabinet, p: bool) -> u8 { let k = if (p) { let x = close_letter(b); a } else { let x = close_letter(a); b }; close_letter(k) }\n'+O+'let n = f(a, b, true); assert(n <= u8(6)) }',
'v2_if_then_return_name':'fn f(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { let k = if (p) { let x = close_letter(b); a } else { let x = close_letter(a); b }; k }\n'+O+'let k = f(a, b, true); let n = close_letter(k); assert(n <= u8(6)) }',
'v3_statement_before_if':'fn f(a: Cabinet, b: Cabinet, i: u8) -> Cabinet { let p = i < u8(3); if (p) { let x = close_letter(b); a } else { let x = close_letter(a); b } }\n'+O+'let k = f(a, b, u8(1)); let n = close_letter(k); assert(n <= u8(6)) }',
'v4_nested_if_minimal':'fn f(a: Cabinet, b: Cabinet, p: bool, q: bool) -> Cabinet { if (p) { let x = close_letter(b); a } else { if (q) { let x = close_letter(b); a } else { let x = close_letter(a); b } } }\n'+O+'let k = f(a, b, true, false); let n = close_letter(k); assert(n <= u8(6)) }',
'v5_nested_as_and':'fn f(a: Cabinet, b: Cabinet, p: bool, q: bool) -> Cabinet { if (p && q) { let x = close_letter(b); a } else { let x = close_letter(a); b } }\n'+O+'let k = f(a, b, true, false); let n = close_letter(k); assert(n <= u8(6)) }',
'v6_one_of_three_if':'fn f(a: Cabinet, b: Cabinet, c: Cabinet, p: bool) -> Cabinet { let z = close_letter(c); if (p) { let x = close_letter(b); a } else { let x = close_letter(a); b } }\n'+O+'let c = open_letter(u8(7)); let k = f(a, b, c, true); let n = close_letter(k); assert(n <= u8(6)) }',
'v7_keep_or_close_whole':'fn f(a: Cabinet, keep: bool) -> Cabinet { if (keep) { a } else { let x = close_letter(a); Cabinet::Vacant } }\nfn main() -> unit { let k = f(open_letter(u8(5)), false); let n = close_letter(k); assert(n == u8(0)) }',
'v8_keep_or_close_in_match':'fn f(a: Cabinet, keep: bool) -> Cabinet { match a { Vacant => { Cabinet::Vacant }, Sealed(p) => { if (keep) { Cabinet::Sealed(p) } else { let x = close_letter(Cabinet::Sealed(p)); Cabinet::Vacant } }, } }\nfn main() -> unit { let k = f(open_letter(u8(5)), false); let n = close_letter(k); assert(n == u8(0)) }',
'v9_if_in_main_runtime':'fn f(i: u8) -> u8 { let a = open_letter(u8(5)); let b = open_letter(u8(6)); let k = if (i < u8(3)) { let x = close_letter(b); a } else { let x = close_letter(a); b }; close_letter(k) }\nfn main() -> unit { let n = f(u8(1)); assert(n <= u8(6)) }',
'va_BAD_loop':'fn f(a: Cabinet, b: Cabinet, p: bool) -> u8 { let k = if (p) { let x = close_letter(b); a } else { let x = close_letter(a); b }; u8(1) }\n'+O+'let n = f(a, b, true); unit }',
}
for d in pre:
    os.makedirs(f'/tmp/w/v30/{d}',exist_ok=True)
    for n,s in D.items(): open(f'/tmp/w/v30/{d}/{n}.nl','w').write(pre[d]+s+'\n')
