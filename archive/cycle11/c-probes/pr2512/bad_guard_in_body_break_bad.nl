fn f(s: span<read,usize>, t: span<read,usize>, n: usize) -> usize {
    let size = len(s); let k = loop (i = usize(0), q = n) { if (i < usize(2)) { if (q <= size) { continue(i + usize(1), q); } else { break q; } } else { break q; } }; size - k
}
fn main() -> unit {
    let a = Array<usize,3>{usize(3), usize(1), usize(7)};
    let v0 = loan_read(a) { |x| f(subspan(array_span(x), usize(0), usize(3)), subspan(array_span(x), usize(0), usize(3)), usize(0)) };
    let v1 = loan_read(a) { |x| f(subspan(array_span(x), usize(0), usize(0)), subspan(array_span(x), usize(0), usize(1)), usize(5)) };
    unit
}
