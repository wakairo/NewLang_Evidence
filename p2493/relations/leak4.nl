fn see(x: u8) -> unit { assert(x != u8(77)); unit }
fn f(a: ref<read,Array<u8,6>>, p: usize, q: usize, c: bool, d: bool) -> unit {
    let t = array_span(a);
    if (q <= usize(6)) {
        let n = if (c) {
            let y = if (d) { if (p < q) { usize(1) } else { return unit; } } else { if (p < q) { usize(2) } else { return unit; } };
            y
        } else { usize(0) };
        if (n < q) { see(read(element(t, p))) } else { unit }
    } else { unit }
}
fn main() -> unit { let a = Array<u8,6>{u8(1),u8(2),u8(3),u8(4),u8(5),u8(6)}; loan_read(a) { |r| f(r, usize(7), usize(5), false, true) }; unit }
