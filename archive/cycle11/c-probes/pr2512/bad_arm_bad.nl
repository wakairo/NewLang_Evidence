fn f(s: span<read,usize>, t: span<read,usize>, n: usize) -> usize {
    let size = len(s); let k = if (len(t) < usize(9)) { loop (i = usize(0), m = n) { if (i < usize(2)) { continue(i + usize(1), m); } else { break m; } } } else { loop (i = usize(0), m = n) { if (i < usize(2)) { continue(i + usize(1), m); } else { break m; } } }; let d = if (n < size) { size - k } else { usize(0) }; size - k
}
fn main() -> unit {
    let a = Array<usize,3>{usize(3), usize(1), usize(7)};
    let v0 = loan_read(a) { |x| f(subspan(array_span(x), usize(0), usize(3)), subspan(array_span(x), usize(0), usize(3)), usize(0)) };
    let v1 = loan_read(a) { |x| f(subspan(array_span(x), usize(0), usize(0)), subspan(array_span(x), usize(0), usize(1)), usize(5)) };
    unit
}
