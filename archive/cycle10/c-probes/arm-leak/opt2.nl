fn see(x: u8) -> unit { unit }
fn rem(a: usize, b: usize) -> usize { if (b != usize(0)) { a % b } else { usize(0) } }
fn remq(a: usize, b: usize) -> bool { if (b != usize(0)) { let m = a % b; m <= a } else { true } }
fn f(s: ref<read,Array<u8,6>>, a: usize, b: usize, c: bool) -> unit {
 let t = array_span(s);
 let o = if (b != usize(0)) { Option<usize>::Some(a % b) } else { Option<usize>::Some(usize(0)) }; match o { Some(v) => { if (v <= a) { if (b <= usize(6)) { see(read(element(t, b - usize(1)))) } else { unit } } else { unit } }, None => { unit } }
}
fn main() -> unit { let a = Array<u8,6>{u8(1),u8(2),u8(3),u8(4),u8(5),u8(6)}; loan_read(a) { |r| f(r, usize(9), usize(0), true) }; unit }
