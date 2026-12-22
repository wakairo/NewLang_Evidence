fn f(x: u8) -> u8 { let i = if (x < u8(9)) { x } else { u8(9) }; let v = loan_read(i) { |r| read(r) }; v + u8(1) }
fn main() -> unit { let q0 = f(u8(3)); assert(q0 == u8(4)); let q1 = f(u8(8)); assert(q1 == u8(9)); let q2 = f(u8(9)); assert(q2 == u8(10)); let q3 = f(u8(255)); assert(q3 == u8(10)); unit }
