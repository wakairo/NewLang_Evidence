fn f0(n: usize) -> usize { if (n < usize(1)) { usize(1) } else { usize(2) } }
fn f1(n: usize) -> usize { if (n < usize(2)) { usize(1) } else { usize(2) } }
fn f2(n: usize) -> usize { if (n < usize(3)) { usize(1) } else { usize(2) } }
fn f3(n: usize) -> usize { if (n < usize(4)) { usize(1) } else { usize(2) } }
fn f4(n: usize) -> usize { if (n < usize(5)) { usize(1) } else { usize(2) } }
fn f5(n: usize) -> usize { if (n < usize(6)) { usize(1) } else { usize(2) } }
fn f6(n: usize) -> usize { if (n < usize(7)) { usize(1) } else { usize(2) } }
fn f7(n: usize) -> usize { if (n < usize(8)) { usize(1) } else { usize(2) } }
fn main() -> unit {
 let x0 = f0(usize(0)); assert(x0 == usize(1));
 let x1 = f1(usize(0)); assert(x1 == usize(1));
 let x2 = f2(usize(0)); assert(x2 == usize(1));
 let x3 = f3(usize(0)); assert(x3 == usize(1));
 let x4 = f4(usize(0)); assert(x4 == usize(1));
 let x5 = f5(usize(0)); assert(x5 == usize(1));
 let x6 = f6(usize(0)); assert(x6 == usize(1));
 let x7 = f7(usize(0)); assert(x7 == usize(1));
 unit }
