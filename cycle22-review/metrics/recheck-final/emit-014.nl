fn f(s: span<read,usize>, n: usize, t: span<read,usize>, q: usize, x: usize) -> usize {
 if (n <= len(s)) {
 let r = loop (lo = usize(0), hi = n) {
 if (lo < hi) {
 let d = hi - lo;
 let h = d / usize(2);
 let mid = lo + h;
 let e = read(element(s, mid));
 if (e == usize(14)) { break mid;
 }
 else { unit };
 if (e == q) { return mid;
 }
 else {
 if (e < q) { continue(mid + usize(1), hi);
 }
 else { continue(lo, mid);
 } } }
 else { break lo;
 } };
 r }
 else { usize(91) } }
fn main() -> unit {
 let a = Array<usize,6>{usize(11), usize(12), usize(13), usize(16), usize(15), usize(17)};
 let b = Array<usize,6>{usize(17), usize(16), usize(15), usize(14), usize(13), usize(11)};
 let c = Array<usize,8>{usize(1), usize(2), usize(3), usize(4), usize(5), usize(6), usize(7), usize(8)};
 let v0 = loan_read(a) { |r| loan_read(c) { |z| f(subspan(array_span(r), usize(0), usize(0)), usize(0), array_span(z), usize(13), usize(14)) } };
 assert(v0 == usize(0));
 let v1 = loan_read(b) { |r| loan_read(c) { |z| f(subspan(array_span(r), usize(0), usize(0)), usize(0), array_span(z), usize(15), usize(14)) } };
 assert(v1 == usize(0));
 let v2 = loan_read(a) { |r| loan_read(c) { |z| f(subspan(array_span(r), usize(0), usize(1)), usize(1), array_span(z), usize(13), usize(14)) } };
 assert(v2 == usize(1));
 let v3 = loan_read(b) { |r| loan_read(c) { |z| f(subspan(array_span(r), usize(0), usize(1)), usize(1), array_span(z), usize(15), usize(14)) } };
 assert(v3 == usize(0));
 let v4 = loan_read(a) { |r| loan_read(c) { |z| f(array_span(r), usize(2), array_span(z), usize(13), usize(14)) } };
 assert(v4 == usize(2));
 let v5 = loan_read(b) { |r| loan_read(c) { |z| f(array_span(r), usize(2), array_span(z), usize(15), usize(14)) } };
 assert(v5 == usize(0));
 let v6 = loan_read(a) { |r| loan_read(c) { |z| f(subspan(array_span(r), usize(0), usize(6)), usize(6), array_span(z), usize(13), usize(14)) } };
 assert(v6 == usize(2));
 let v7 = loan_read(b) { |r| loan_read(c) { |z| f(subspan(array_span(r), usize(0), usize(6)), usize(6), array_span(z), usize(15), usize(14)) } };
 assert(v7 == usize(3));
 unit
}
