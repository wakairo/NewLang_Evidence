exec(open('/tmp/w/mk30.py').read().split("D={")[0])
import os
D={
'n1_choose_then_close':'fn f(i: u8) -> u8 { let a = open_letter(u8(5)); let b = open_letter(u8(6)); let k = if (i < u8(3)) { let x = close_letter(b); a } else { let x = close_letter(a); b }; close_letter(k) }\nfn main() -> unit { let n = f(u8(1)); let m = f(u8(7)); assert(n <= u8(6)) }',
'n2_choose_bool_param':'fn f(p: bool) -> u8 { let a = open_letter(u8(5)); let b = open_letter(u8(6)); let k = if (p) { let x = close_letter(b); a } else { let x = close_letter(a); b }; close_letter(k) }\nfn main() -> unit { let n = f(true); assert(n <= u8(6)) }',
'n3_choose_then_return':'fn f(p: bool) -> Cabinet { let a = open_letter(u8(5)); let b = open_letter(u8(6)); if (p) { let x = close_letter(b); a } else { let x = close_letter(a); b } }\nfn main() -> unit { let k = f(true); let n = close_letter(k); assert(n <= u8(6)) }',
'n4_helper_then_close':'fn g(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { if (p) { let x = close_letter(b); a } else { let x = close_letter(a); b } }\nfn f(i: u8) -> u8 { let a = open_letter(u8(5)); let b = open_letter(u8(6)); let k = g(a, b, i < u8(3)); close_letter(k) }\nfn main() -> unit { let n = f(u8(1)); let m = f(u8(7)); assert(n <= u8(6)) }',
'n5_unused_f':'fn f(p: bool) -> u8 { let a = open_letter(u8(5)); let b = open_letter(u8(6)); let k = if (p) { let x = close_letter(b); a } else { let x = close_letter(a); b }; close_letter(k) }\nfn main() -> unit { unit }',
}
for d in pre:
    os.makedirs(f'/tmp/w/x30/{d}',exist_ok=True)
    for n,s in D.items(): open(f'/tmp/w/x30/{d}/{n}.nl','w').write(pre[d]+s+'\n')
