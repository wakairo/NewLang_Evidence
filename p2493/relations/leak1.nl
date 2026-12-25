fn see(x: u8) -> unit { unit }
fn f(a: ref<read,Array<u8,6>>, p: usize, c: bool, d: bool) -> unit {
    let t = array_span(a);
    let n = if (c) {
        let y = if (d) { assert(p <= usize(2)); usize(1) } else { assert(p <= usize(2)); usize(2) };
        y
    } else { usize(0) };
    if (n < usize(3)) { see(read(element(t, p))) } else { unit }
}
fn main() -> unit { let a = Array<u8,6>{u8(1),u8(2),u8(3),u8(4),u8(5),u8(6)}; loan_read(a) { |r| f(r, usize(9), false, true) }; unit }
