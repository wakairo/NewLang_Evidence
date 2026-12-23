struct T { a: u8, b: usize }
sum S { A, B(u8) }
fn mk(a: u8) -> T { T { a: a, b: usize(1) } }
fn ms(a: u8) -> S { if (a < u8(3)) { S::B(a) } else { S::A } }
fn once(v: u32) -> u32 { match try_allocate_one<u32>() { None => { u32(0) }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); v }, } }
fn f(n: usize, x: u8) -> unit { let w = ms(x); match w { A => { loop (i = usize(0), t = n < usize(9)) { if (i < n) { let c = once(u32(1)); continue(i + usize(1), t); } else { break unit; } }; unit }, B(y) => { loop (i = usize(0), t = n < usize(9)) { if (i < n) { let c = once(u32(1)); continue(i + usize(1), t); } else { break unit; } }; unit }, }; unit }
fn main() -> unit { f(usize(0), u8(1)); f(usize(1), u8(5)); f(usize(3), u8(1)); unit }
