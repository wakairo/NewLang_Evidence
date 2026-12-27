fn hanoi(n: u32, from: u8, to: u8, via: u8, moves: ref<write,m32>) -> unit { if (n == u32(0)) { return unit; } else { unit }; hanoi(n - u32(1), from, via, to, moves); store(moves, read(moves) + m32(1)); hanoi(n - u32(1), via, to, from, moves) }
fn main() -> unit { let m = m32(0); loan_write(m) { |p| hanoi(u32(27), u8(0), u8(1), u8(2), p) }; assert(m == m32(134217727)); unit }
