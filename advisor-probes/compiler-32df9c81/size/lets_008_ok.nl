fn f(n: usize) -> usize {
 let a0 = if (n < usize(1)) { usize(1) } else { usize(2) };
 let a1 = if (n < usize(2)) { usize(1) } else { usize(2) };
 let a2 = if (n < usize(3)) { usize(1) } else { usize(2) };
 let a3 = if (n < usize(4)) { usize(1) } else { usize(2) };
 let a4 = if (n < usize(5)) { usize(1) } else { usize(2) };
 let a5 = if (n < usize(6)) { usize(1) } else { usize(2) };
 let a6 = if (n < usize(7)) { usize(1) } else { usize(2) };
 let a7 = if (n < usize(8)) { usize(1) } else { usize(2) };
 a7
}
fn main() -> unit { let x = f(usize(0)); assert(x == usize(1)); unit }
