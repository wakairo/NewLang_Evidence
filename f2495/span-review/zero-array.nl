fn see(x: u8) -> unit { unit }
fn g(s: span<read,u8>) -> unit { if (usize(0) < len(s)) { see(read(element(s, usize(0)))) } else { unit } }
fn main() -> unit {
let e = Array<u8,0>{}; loan_read(e) { |p| g(array_span(p)) };
 unit }
