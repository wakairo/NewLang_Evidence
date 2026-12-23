struct P { a: u8, b: u8 }
struct T { v0: u8, v1: u8, v2: u8 }
fn f(xs: ref<write, Array<u8, 3>>, ys: ref<write, Array<u8, 3>>, x: u8, k: usize) -> T { let xs_ = array_span(xs); let ys_ = array_span(ys); let v0 = u8(1); let v1 = u8(0); let v2 = u8(3);  loop (i = usize(0)) { if (i < k) {  if (i < usize(2)) { let t1 = v2; let t2 = if (t1 < u8(255)) { t1 + u8(1) } else { u8(0) }; loan_write(v1) { |q| store(q, t2) }; let t3 = read(element(xs_, usize(2))); loan_write(v2) { |q| store(q, t3) }; unit } else { if (v1 == u8(7)) {  unit } else { let t4 = u8(0); loan_write(v2) { |q| store(q, t4) }; let t5 = x; loan_write(v0) { |q| store(q, t5) }; unit }; if (x < u8(5)) { if (i < usize(3)) { let t6 = u8(0); store(element(ys_, i), t6); } else { unit }; unit } else {  unit }; unit }; continue(i + usize(1)); } else {  break unit; } };  T { v0: v0, v1: v1, v2: v2 } }
fn main() -> unit {
let xs0 = Array<u8, 3>{u8(1), u8(2), u8(3)}; let ys0 = Array<u8, 3>{u8(4), u8(5), u8(6)};
let o0 = loan_write(xs0) { |a| loan_write(ys0) { |b| f(a, b, u8(0), usize(3)) } };
let x00 = loan_read(xs0) { |a| read(element(array_span(a), usize(0))) }; assert(x00 == u8(1)); let y00 = loan_read(ys0) { |a| read(element(array_span(a), usize(0))) }; assert(y00 == u8(4));
let x01 = loan_read(xs0) { |a| read(element(array_span(a), usize(1))) }; assert(x01 == u8(2)); let y01 = loan_read(ys0) { |a| read(element(array_span(a), usize(1))) }; assert(y01 == u8(5));
let x02 = loan_read(xs0) { |a| read(element(array_span(a), usize(2))) }; assert(x02 == u8(3)); let y02 = loan_read(ys0) { |a| read(element(array_span(a), usize(2))) }; assert(y02 == u8(0));
let v00 = o0@v0; assert(v00 == u8(0));
let v10 = o0@v1; assert(v10 == u8(4));
let v20 = o0@v2; assert(v20 == u8(0));
let xs1 = Array<u8, 3>{u8(1), u8(2), u8(3)}; let ys1 = Array<u8, 3>{u8(4), u8(5), u8(6)};
let o1 = loan_write(xs1) { |a| loan_write(ys1) { |b| f(a, b, u8(1), usize(4)) } };
let x10 = loan_read(xs1) { |a| read(element(array_span(a), usize(0))) }; assert(x10 == u8(1)); let y10 = loan_read(ys1) { |a| read(element(array_span(a), usize(0))) }; assert(y10 == u8(4));
let x11 = loan_read(xs1) { |a| read(element(array_span(a), usize(1))) }; assert(x11 == u8(2)); let y11 = loan_read(ys1) { |a| read(element(array_span(a), usize(1))) }; assert(y11 == u8(5));
let x12 = loan_read(xs1) { |a| read(element(array_span(a), usize(2))) }; assert(x12 == u8(3)); let y12 = loan_read(ys1) { |a| read(element(array_span(a), usize(2))) }; assert(y12 == u8(0));
let v01 = o1@v0; assert(v01 == u8(1));
let v11 = o1@v1; assert(v11 == u8(4));
let v21 = o1@v2; assert(v21 == u8(0));
let xs2 = Array<u8, 3>{u8(1), u8(2), u8(3)}; let ys2 = Array<u8, 3>{u8(4), u8(5), u8(6)};
let o2 = loan_write(xs2) { |a| loan_write(ys2) { |b| f(a, b, u8(255), usize(0)) } };
let x20 = loan_read(xs2) { |a| read(element(array_span(a), usize(0))) }; assert(x20 == u8(1)); let y20 = loan_read(ys2) { |a| read(element(array_span(a), usize(0))) }; assert(y20 == u8(4));
let x21 = loan_read(xs2) { |a| read(element(array_span(a), usize(1))) }; assert(x21 == u8(2)); let y21 = loan_read(ys2) { |a| read(element(array_span(a), usize(1))) }; assert(y21 == u8(5));
let x22 = loan_read(xs2) { |a| read(element(array_span(a), usize(2))) }; assert(x22 == u8(3)); let y22 = loan_read(ys2) { |a| read(element(array_span(a), usize(2))) }; assert(y22 == u8(6));
let v02 = o2@v0; assert(v02 == u8(1));
let v12 = o2@v1; assert(v12 == u8(0));
let v22 = o2@v2; assert(v22 == u8(3));
unit }
