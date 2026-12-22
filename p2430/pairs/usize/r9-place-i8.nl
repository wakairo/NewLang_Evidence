fn f(x: i8) -> i8 { let i = i8(0); if (x < i8(9)) { loan_write(i) { |r| store(r, x) } } else { loan_write(i) { |r| store(r, i8(9)) } }; i + i8(1) }
fn main() -> unit { let q0 = f(i8(3)); assert(q0 == i8(4)); let q1 = f(i8(8)); assert(q1 == i8(9)); let q2 = f(i8(9)); assert(q2 == i8(10)); let q3 = f(i8(110)); assert(q3 == i8(10)); unit }
