fn sw(a: ref<write,Array<u8,4>>, b: ref<write,Array<u8,4>>) -> unit {
    let av = array_span(a); let bv = array_span(b);
    loop (i = usize(0)) { if (i < usize(4)) { let o = replace(element(av, i), read(element(bv, i))); let q = replace(element(bv, i), o); continue(i + usize(1)); } else { break unit; } }
}
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let b = Array<u8,4>{u8(0),u8(0),u8(0),u8(0)};
 let u = loan_write(a) { |s| loan_write(b) { |d| sw(s, d) } }; unit }
