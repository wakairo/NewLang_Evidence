fn copy(d: ref<write,Array<u8,4>>, s: ref<read,Array<u8,4>>) -> unit {
    let dv = array_span(d); let sv = array_span(s);
    loop (i = usize(0)) { if (i < usize(4)) { let o = replace(element(dv, i), read(element(sv, i))); continue(i + usize(1)); } else { break unit; } }
}
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let b = Array<u8,4>{u8(0),u8(0),u8(0),u8(0)};
 let u = loan_read(a) { |s| loan_write(b) { |d| copy(d, s) } }; let z = loan_read(b) { |r| read(element(array_span(r), usize(3))) }; assert(z == u8(4)); unit }
