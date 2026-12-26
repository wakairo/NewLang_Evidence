fn f(s: span<read,usize>, t: span<read,usize>, n: usize, x: usize, q: usize, c: bool, w: Option<usize>) -> usize {
 let size = len(s);
 let z = usize(1);
 if (n <= size) {
 let k = if (c) {
 loop (i = usize(0), m = n) {
 let e = len(subspan(s, usize(0), m));
 if (i < usize(2)) {
 if (c) { continue(i + usize(1), m);
 }
 else {
 if (m > usize(0)) {
 let j = m - usize(1);
 continue(i + usize(1), j);
 }
 else { break m;
 } } }
 else { break m;
 } } }
 else {
 loop (i = usize(0), m = n) {
 let e = len(subspan(s, usize(0), m));
 if (i < usize(2)) {
 if (c) { continue(i + usize(1), m);
 }
 else {
 if (m > usize(0)) {
 let j = m - usize(1);
 continue(i + usize(1), j);
 }
 else { break m;
 } } }
 else { break m;
 } } };
 len(subspan(s, usize(0), k)) }
 else { usize(91) } }
fn main() -> unit {
 let a = Array<usize,7>{usize(11), usize(12), usize(13), usize(14), usize(15), usize(16), usize(17)};
 let b = Array<usize,9>{usize(0), usize(1), usize(2), usize(3), usize(4), usize(5), usize(6), usize(7), usize(8)};
 let v0 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(6)), array_span(y), usize(2), usize(9), usize(1), true, Option<usize>::Some(usize(1))) } };
 assert(v0 == usize(2));
 let v1 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(6)), array_span(y), usize(5), usize(9), usize(1), false, Option<usize>::None) } };
 assert(v1 == usize(3));
 let v2 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(4)), array_span(y), usize(3), usize(8), usize(2), true, Option<usize>::None) } };
 assert(v2 == usize(3));
 let v3 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(4)), array_span(y), usize(1), usize(8), usize(0), false, Option<usize>::Some(usize(1))) } };
 assert(v3 == usize(0));
 let v4 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(3)), array_span(y), usize(3), usize(7), usize(3), false, Option<usize>::Some(usize(1))) } };
 assert(v4 == usize(1));
 let v5 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(3)), array_span(y), usize(8), usize(9), usize(2), true, Option<usize>::Some(usize(1))) } };
 assert(v5 == usize(91));
 let v6 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(0)), array_span(y), usize(0), usize(2), usize(0), true, Option<usize>::None) } };
 assert(v6 == usize(0));
 let v7 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(5)), array_span(y), usize(8), usize(8), usize(2), false, Option<usize>::None) } };
 assert(v7 == usize(91));
 let v8 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(3)), array_span(y), usize(2), usize(9), usize(2), true, Option<usize>::Some(usize(1))) } };
 assert(v8 == usize(2));
 let v9 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(3)), array_span(y), usize(2), usize(9), usize(2), false, Option<usize>::None) } };
 assert(v9 == usize(0));
 let v10 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(6)), array_span(y), usize(2), usize(9), usize(5), true, Option<usize>::Some(usize(1))) } };
 assert(v10 == usize(2));
 let v11 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(6)), array_span(y), usize(3), usize(9), usize(5), false, Option<usize>::None) } };
 assert(v11 == usize(1));
 let v12 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(6)), array_span(y), usize(2), usize(9), usize(5), false, Option<usize>::Some(usize(1))) } };
 assert(v12 == usize(0));
 let v13 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(4)), array_span(y), usize(0), usize(9), usize(5), true, Option<usize>::None) } };
 assert(v13 == usize(0));
 let v14 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(4)), array_span(y), usize(0), usize(9), usize(1), false, Option<usize>::Some(usize(1))) } };
 assert(v14 == usize(0));
 let v15 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(5)), array_span(y), usize(8), usize(8), usize(5), true, Option<usize>::Some(usize(1))) } };
 assert(v15 == usize(91));
 let v16 = loan_read(a) { |r| loan_read(b) { |y| f(subspan(array_span(r), usize(0), usize(5)), array_span(y), usize(8), usize(8), usize(1), true, Option<usize>::None) } };
 assert(v16 == usize(91));
 unit
}
