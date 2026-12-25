fn see(x: u8) -> unit { unit }
fn f(s: ref<read,Array<u8,6>>, a: usize, b: usize) -> unit {
    let t = array_span(s);
    let n = if (a <= usize(5)) { a / usize(2) } else { usize(0) };
    if (n <= b) { see(read(element(t, a))) } else { unit }
}
fn main() -> unit {
    let a = Array<u8,6>{u8(1),u8(2),u8(3),u8(4),u8(5),u8(6)};
    loop (i = usize(0)) { if (i < usize(12)) { loan_read(a) { |r| f(r, i, usize(0)) }; continue(i + usize(1)); } else { break unit; } }
}
