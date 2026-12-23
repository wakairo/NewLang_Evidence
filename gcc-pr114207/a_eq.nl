fn f(ys: ref<write, Array<u8, 3>>, x: usize) -> unit { let ys_ = array_span(ys); if (x == usize(2)) { store(element(ys_, x), u8(0)); } else { unit } }
fn main() -> unit { let ys0 = Array<u8, 3>{u8(4), u8(5), u8(6)}; let r = loan_write(ys0) { |b| f(b, usize(2)) }; let y2 = loan_read(ys0) { |a| read(element(array_span(a), usize(2))) }; assert(y2 == u8(0));
 let zs0 = Array<u8, 3>{u8(4), u8(5), u8(6)}; let s = loan_write(zs0) { |b| f(b, usize(2)) }; let z2 = loan_read(zs0) { |a| read(element(array_span(a), usize(2))) }; assert(z2 == u8(0)); unit }
