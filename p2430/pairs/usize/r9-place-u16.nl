fn f(x: u16) -> u16 { let i = u16(0); if (x < u16(9)) { loan_write(i) { |r| store(r, x) } } else { loan_write(i) { |r| store(r, u16(9)) } }; i + u16(1) }
fn main() -> unit { let q0 = f(u16(3)); assert(q0 == u16(4)); let q1 = f(u16(8)); assert(q1 == u16(9)); let q2 = f(u16(9)); assert(q2 == u16(10)); let q3 = f(u16(110)); assert(q3 == u16(10)); unit }
