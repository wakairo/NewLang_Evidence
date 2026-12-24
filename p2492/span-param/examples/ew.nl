fn f(p: ref<write,usize>, q: span<read,usize>) -> usize { let k = if (usize(0) < len(q)) { read(element(q, usize(0))) } else { usize(1) }; store(p, usize(99)); k }
fn main() -> unit { let a = Array<usize,4>{usize(1), usize(2), usize(3), usize(0)};
 let b = usize(7);
let v = loan_write(b) { |p| loan_read(a) { |r| f(p, array_span(r)) } }; unit }
