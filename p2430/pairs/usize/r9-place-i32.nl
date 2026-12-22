fn f(x: i32) -> i32 { let i = i32(0); if (x < i32(9)) { loan_write(i) { |r| store(r, x) } } else { loan_write(i) { |r| store(r, i32(9)) } }; i + i32(1) }
fn main() -> unit { let q0 = f(i32(3)); assert(q0 == i32(4)); let q1 = f(i32(8)); assert(q1 == i32(9)); let q2 = f(i32(9)); assert(q2 == i32(10)); let q3 = f(i32(110)); assert(q3 == i32(10)); unit }
