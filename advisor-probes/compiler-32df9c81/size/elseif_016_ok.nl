fn f(n: usize) -> usize {
 if (n == usize(1)) { usize(7) } else if (n == usize(2)) { usize(8) } else if (n == usize(3)) { usize(9) } else if (n == usize(4)) { usize(10) } else if (n == usize(5)) { usize(11) } else if (n == usize(6)) { usize(12) } else if (n == usize(7)) { usize(13) } else if (n == usize(8)) { usize(14) } else if (n == usize(9)) { usize(15) } else if (n == usize(10)) { usize(16) } else if (n == usize(11)) { usize(17) } else if (n == usize(12)) { usize(18) } else if (n == usize(13)) { usize(19) } else if (n == usize(14)) { usize(20) } else if (n == usize(15)) { usize(21) } else if (n == usize(16)) { usize(22) } else { usize(0) }
}
fn main() -> unit { let x = f(usize(1)); assert(x == usize(7)); unit }
