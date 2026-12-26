export(c) fn a(x: u8) -> u8 { x }
fn main() -> unit { let a1 = Array<u8,1>{u8(1)}; loan_read(a1) { |r| let q = read(element(array_span(r), usize(1))); }; }
