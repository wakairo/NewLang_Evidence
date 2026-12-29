fn f(d: span<write,m16>, s: span<read,m16>, k: usize, i: usize) -> usize {
 if (k <= len(d) && k <= len(s)) {
 let m = len(d) - k;
 let e = len(s) - k;
 if (m == e) { copy_elements(subspan(d, k, m), subspan(s, k, e));
 if (i < len(d)) {
 if (read(element(d, i)) == m16(3)) { usize(3) }
 else {
 if (read(element(d, i)) == m16(12)) { usize(12) }
 else { usize(1) } } }
 else { usize(80) } }
 else { usize(90) } }
 else { usize(91) } }
fn main() -> unit {
 let a = Array<m16,7>{m16(11), m16(12), m16(13), m16(14), m16(15), m16(16), m16(17)};
 let b = Array<m16,5>{m16(3), m16(2), m16(3), m16(5), m16(6)};
 let v0 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(5)), subspan(array_span(q), usize(0), usize(5)), usize(0), usize(0)) } };
 assert(v0 == usize(3));
 let v1 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(5)), subspan(array_span(q), usize(0), usize(5)), usize(0), usize(1)) } };
 assert(v1 == usize(1));
 let v2 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(7)), subspan(array_span(q), usize(0), usize(5)), usize(2), usize(0)) } };
 assert(v2 == usize(90));
 let v3 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(7)), subspan(array_span(q), usize(0), usize(5)), usize(2), usize(3)) } };
 assert(v3 == usize(90));
 let v4 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(5)), subspan(array_span(q), usize(0), usize(3)), usize(1), usize(0)) } };
 assert(v4 == usize(90));
 let v5 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(5)), subspan(array_span(q), usize(0), usize(3)), usize(1), usize(2)) } };
 assert(v5 == usize(90));
 let v6 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(3)), subspan(array_span(q), usize(0), usize(5)), usize(1), usize(0)) } };
 assert(v6 == usize(90));
 let v7 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(3)), subspan(array_span(q), usize(0), usize(5)), usize(1), usize(2)) } };
 assert(v7 == usize(90));
 let v8 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(0)), subspan(array_span(q), usize(0), usize(0)), usize(0), usize(0)) } };
 assert(v8 == usize(80));
 let v9 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(1)), subspan(array_span(q), usize(0), usize(0)), usize(0), usize(0)) } };
 assert(v9 == usize(90));
 let v10 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(2)), subspan(array_span(q), usize(0), usize(2)), usize(2), usize(0)) } };
 assert(v10 == usize(3));
 let v11 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(2)), subspan(array_span(q), usize(0), usize(2)), usize(2), usize(3)) } };
 assert(v11 == usize(80));
 let v12 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(7)), subspan(array_span(q), usize(0), usize(5)), usize(1), usize(0)) } };
 assert(v12 == usize(90));
 let v13 = loan_write(a) { |r| loan_read(b) { |q| f(subspan(array_span(r), usize(0), usize(7)), subspan(array_span(q), usize(0), usize(5)), usize(1), usize(2)) } };
 assert(v13 == usize(90));
 unit
}
