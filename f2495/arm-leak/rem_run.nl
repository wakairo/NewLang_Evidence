fn see(x: u8) -> unit { unit }
fn f(s: ref<read,Array<u8,6>>, a: usize, b: usize) -> unit {
    let t = array_span(s);
    let n = if (b != usize(0)) { a % b } else { usize(0) };
    if (b <= usize(6)) { if (n <= a) { see(read(element(t, b - usize(1)))) } else { unit } } else { unit }
}
fn main() -> unit { let a = Array<u8,6>{u8(1),u8(2),u8(3),u8(4),u8(5),u8(6)}; loan_read(a) { |r| f(r, usize(9), usize(0)) }; unit }
