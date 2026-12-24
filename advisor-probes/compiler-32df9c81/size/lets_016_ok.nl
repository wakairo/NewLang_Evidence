fn f(n: usize) -> usize {
 let a0 = if (n < usize(1)) { usize(1) } else { usize(2) };
 let a1 = if (n < usize(2)) { usize(1) } else { usize(2) };
 let a2 = if (n < usize(3)) { usize(1) } else { usize(2) };
 let a3 = if (n < usize(4)) { usize(1) } else { usize(2) };
 let a4 = if (n < usize(5)) { usize(1) } else { usize(2) };
 let a5 = if (n < usize(6)) { usize(1) } else { usize(2) };
 let a6 = if (n < usize(7)) { usize(1) } else { usize(2) };
 let a7 = if (n < usize(8)) { usize(1) } else { usize(2) };
 let a8 = if (n < usize(9)) { usize(1) } else { usize(2) };
 let a9 = if (n < usize(10)) { usize(1) } else { usize(2) };
 let a10 = if (n < usize(11)) { usize(1) } else { usize(2) };
 let a11 = if (n < usize(12)) { usize(1) } else { usize(2) };
 let a12 = if (n < usize(13)) { usize(1) } else { usize(2) };
 let a13 = if (n < usize(14)) { usize(1) } else { usize(2) };
 let a14 = if (n < usize(15)) { usize(1) } else { usize(2) };
 let a15 = if (n < usize(16)) { usize(1) } else { usize(2) };
 a15
}
fn main() -> unit { let x = f(usize(0)); assert(x == usize(1)); unit }
