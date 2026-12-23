fn f(ys: ref<write, Array<u8, 3>>, x: usize, n: usize, v: u8) -> u8 {
  let ys_ = array_span(ys);
  let c0 = if (v < u8(9)) { u8(1) } else { v / u8(5) }; let c1 = if (c0 < u8(5)) { u8(20) } else { c0 / u8(2) }; let c2 = if (c1 < u8(42)) { u8(21) } else { c1 / u8(3) }; let c3 = if (c2 < u8(79)) { u8(22) } else { c2 / u8(4) }; let c4 = if (c3 < u8(116)) { u8(23) } else { c3 / u8(5) }; let c5 = if (c4 < u8(153)) { u8(24) } else { c4 / u8(6) }; let c6 = if (c5 < u8(190)) { u8(25) } else { c5 / u8(7) }; let c7 = if (c6 < u8(27)) { u8(26) } else { c6 / u8(8) }; let c8 = if (c7 < u8(64)) { u8(27) } else { c7 / u8(2) }; let c9 = if (c8 < u8(101)) { u8(28) } else { c8 / u8(3) }; let c10 = if (c9 < u8(138)) { u8(29) } else { c9 / u8(4) }; let c11 = if (c10 < u8(175)) { u8(30) } else { c10 / u8(5) }; let c12 = if (c11 < u8(12)) { u8(31) } else { c11 / u8(6) }; 
 if (c12 < u8(255)) { unit } else { unit };
  loop (i = usize(0), w = v) { if (i < n) { continue(i + usize(1), if (w < u8(100)) { u8(7) } else { if (w < u8(200)) { w / u8(3) } else { u8(90) } }); } else { if (x == usize(2)) { store(element(ys_, x), u8(0)); } else { unit }; break w; } } }
fn main() -> unit {
let y0 = Array<u8, 3>{u8(4), u8(5), u8(6)}; let r0 = loan_write(y0) { |b| f(b, usize(2), usize(5), u8(3)) }; assert(r0 == u8(7)); let z0 = loan_read(y0) { |a| read(element(array_span(a), usize(2))) }; assert(z0 == u8(0));
let y1 = Array<u8, 3>{u8(4), u8(5), u8(6)}; let r1 = loan_write(y1) { |b| f(b, usize(1), usize(12), u8(43)) }; assert(r1 == u8(7)); let z1 = loan_read(y1) { |a| read(element(array_span(a), usize(2))) }; assert(z1 == u8(6));
let y2 = Array<u8, 3>{u8(4), u8(5), u8(6)}; let r2 = loan_write(y2) { |b| f(b, usize(2), usize(19), u8(83)) }; assert(r2 == u8(7)); let z2 = loan_read(y2) { |a| read(element(array_span(a), usize(2))) }; assert(z2 == u8(0));
let y3 = Array<u8, 3>{u8(4), u8(5), u8(6)}; let r3 = loan_write(y3) { |b| f(b, usize(1), usize(26), u8(123)) }; assert(r3 == u8(7)); let z3 = loan_read(y3) { |a| read(element(array_span(a), usize(2))) }; assert(z3 == u8(6));
let y4 = Array<u8, 3>{u8(4), u8(5), u8(6)}; let r4 = loan_write(y4) { |b| f(b, usize(2), usize(33), u8(163)) }; assert(r4 == u8(7)); let z4 = loan_read(y4) { |a| read(element(array_span(a), usize(2))) }; assert(z4 == u8(0));
let y5 = Array<u8, 3>{u8(4), u8(5), u8(6)}; let r5 = loan_write(y5) { |b| f(b, usize(1), usize(40), u8(203)) }; assert(r5 == u8(7)); let z5 = loan_read(y5) { |a| read(element(array_span(a), usize(2))) }; assert(z5 == u8(6));
unit }
