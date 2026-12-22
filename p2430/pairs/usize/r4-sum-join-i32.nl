sum S { A, B(i32) }
fn f(x: i32) -> i32 { let s = if (x < i32(9)) { S::B(x) } else { S::B(i32(9)) }; match s { A => { i32(0) }, B(v) => { v + i32(1) } } }
fn main() -> unit { let q0 = f(i32(3)); assert(q0 == i32(4)); let q1 = f(i32(8)); assert(q1 == i32(9)); let q2 = f(i32(9)); assert(q2 == i32(10)); let q3 = f(i32(110)); assert(q3 == i32(10)); unit }
