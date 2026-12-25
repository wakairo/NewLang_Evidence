fn see(x: u8) -> unit { unit }
fn rem(a: usize, b: usize) -> usize { if (b != usize(0)) { a % b } else { usize(0) } }
fn remq(a: usize, b: usize) -> bool { if (b != usize(0)) { let m = a % b; m <= a } else { true } }
fn f(s: ref<read,Array<u8,6>>, a: usize, b: usize, c: bool) -> unit {
 let t = array_span(s);
 let n = loop (i = usize(0)) { if (i < usize(3)) { if (b != usize(0)) { let m = a % b; break m; } else { continue(i + usize(1)); } } else { break usize(0); } }; if (n <= a) { if (b <= usize(6)) { see(read(element(t, b - usize(1)))) } else { unit } } else { unit }
}
fn main() -> unit { let a = Array<u8,6>{u8(1),u8(2),u8(3),u8(4),u8(5),u8(6)}; loan_read(a) { |r| f(r, usize(9), usize(0), true) }; unit }
