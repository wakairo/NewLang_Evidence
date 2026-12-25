fn two(a: span<write,u8>, b: span<write,u8>) -> unit { unit }
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_write(a) { |p| two(subspan(array_span(p), usize(0), usize(2)), subspan(array_span(p), usize(1), usize(2))) }; let x = loan_read(a) { |q| read(element(array_span(q), usize(0))) }; assert(x == u8(1)); unit }
