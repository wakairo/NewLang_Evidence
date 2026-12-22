fn f(x: usize, y: usize) -> u8 { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let i = if (x < usize(4)) { x } else { y }; loan_read(a) { |r| read(element(array_span(r), i)) } }
fn main() -> unit { let z = f(usize(1), usize(9)); unit }
