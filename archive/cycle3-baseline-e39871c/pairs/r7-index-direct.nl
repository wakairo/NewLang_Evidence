fn f(x: usize) -> u8 { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; if (x < usize(3)) { loan_read(a) { |r| read(element(array_span(r), x)) } } else { loan_read(a) { |r| read(element(array_span(r), usize(3))) } } }
fn main() -> unit { let q0 = f(usize(0)); assert(q0 == u8(1)); let q1 = f(usize(3)); assert(q1 == u8(4)); let q2 = f(usize(99)); assert(q2 == u8(4)); unit }
