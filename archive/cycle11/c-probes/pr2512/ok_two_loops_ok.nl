fn f(s: span<read,usize>, t: span<read,usize>, n: usize) -> usize {
    let size = len(s); let k = loop (i = usize(0), m = n) { if (i < usize(2)) { continue(i + usize(1), m); } else { break m; } }; if (n < size) { let j = loop (i = usize(0), q = k) { if (i < usize(2)) { let e = size - q; continue(i + usize(1), q); } else { break q; } }; size - j } else { usize(0) }
}
fn main() -> unit {
    let a = Array<usize,3>{usize(3), usize(1), usize(7)};
    let v0 = loan_read(a) { |x| f(subspan(array_span(x), usize(0), usize(0)), subspan(array_span(x), usize(0), usize(0)), usize(0)) };
    let v1 = loan_read(a) { |x| f(subspan(array_span(x), usize(0), usize(1)), subspan(array_span(x), usize(0), usize(3)), usize(0)) };
    let v2 = loan_read(a) { |x| f(subspan(array_span(x), usize(0), usize(3)), subspan(array_span(x), usize(0), usize(3)), usize(2)) };
    let v3 = loan_read(a) { |x| f(subspan(array_span(x), usize(0), usize(3)), subspan(array_span(x), usize(0), usize(1)), usize(3)) };
    let v4 = loan_read(a) { |x| f(subspan(array_span(x), usize(0), usize(3)), subspan(array_span(x), usize(0), usize(1)), usize(1)) };
    unit
}
