fn copy(d: ref<write,Array<u8,4>>, n: ref<write,u8>) -> unit {
    let dv = array_span(d);
    loop (i = usize(0)) { if (i < usize(4)) { let o = replace(element(dv, i), u8(7)); store(n, u8(1)); continue(i + usize(1)); } else { break unit; } }
}
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let b = u8(0); let u = loan_write(a) { |s| loan_write(b) { |d| copy(s, d) } }; unit }
