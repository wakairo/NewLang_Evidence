fn f(s0: span<write,usize>, k: usize, t: span<read,usize>, q: usize, x: usize) -> usize {
 if (k <= len(s0)) {
 let s = subspan(s0, usize(0), k);
 let r = loop (lo = usize(0), hi = len(s)) {
 if (lo < hi) {
 let k = hi - usize(1);
 let e = read(element(s, lo));
 let g = read(element(s, k));
 if (e == usize(14)) { return usize(77);
 }
 else { unit };
 store(element(s, lo), g);
 store(element(s, k), e);
 continue(lo + usize(1), k);
 }
 else { break lo;
 } };
 r }
 else { usize(91) } }
fn main() -> unit {
 let a = Array<usize,6>{usize(11), usize(12), usize(13), usize(16), usize(15), usize(17)};
 let b = Array<usize,6>{usize(17), usize(16), usize(15), usize(14), usize(13), usize(11)};
 let c = Array<usize,8>{usize(1), usize(2), usize(3), usize(4), usize(5), usize(6), usize(7), usize(8)};
 let v0 = loan_write(a) { |r| loan_read(c) { |z| f(array_span(r), usize(0), array_span(z), usize(13), usize(9)) } };
 assert(v0 == usize(0));
 let v1 = loan_write(b) { |r| loan_read(c) { |z| f(array_span(r), usize(0), array_span(z), usize(15), usize(9)) } };
 assert(v1 == usize(0));
 let v2 = loan_write(a) { |r| loan_read(c) { |z| f(array_span(r), usize(1), array_span(z), usize(13), usize(9)) } };
 assert(v2 == usize(1));
 let v3 = loan_write(b) { |r| loan_read(c) { |z| f(array_span(r), usize(1), array_span(z), usize(15), usize(9)) } };
 assert(v3 == usize(1));
 let v4 = loan_write(a) { |r| loan_read(c) { |z| f(array_span(r), usize(2), array_span(z), usize(13), usize(9)) } };
 assert(v4 == usize(1));
 let v5 = loan_write(b) { |r| loan_read(c) { |z| f(array_span(r), usize(2), array_span(z), usize(15), usize(9)) } };
 assert(v5 == usize(1));
 let v6 = loan_write(a) { |r| loan_read(c) { |z| f(array_span(r), usize(6), array_span(z), usize(13), usize(9)) } };
 assert(v6 == usize(3));
 let v7 = loan_write(b) { |r| loan_read(c) { |z| f(array_span(r), usize(6), array_span(z), usize(15), usize(9)) } };
 assert(v7 == usize(3));
 let v8 = loan_read(a) { |r| read(element(array_span(r), usize(0))) };
 assert(v8 == usize(17));
 let v9 = loan_read(a) { |r| read(element(array_span(r), usize(1))) };
 assert(v9 == usize(15));
 let v10 = loan_read(a) { |r| read(element(array_span(r), usize(5))) };
 assert(v10 == usize(12));
 let v11 = loan_read(b) { |r| read(element(array_span(r), usize(0))) };
 assert(v11 == usize(11));
 let v12 = loan_read(b) { |r| read(element(array_span(r), usize(1))) };
 assert(v12 == usize(13));
 let v13 = loan_read(b) { |r| read(element(array_span(r), usize(5))) };
 assert(v13 == usize(16));
 unit
}
