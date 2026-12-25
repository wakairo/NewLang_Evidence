struct Cur { pos: usize, n: usize }
fn f(s: span<read,u8>, c: ref<write,Cur>) -> u8 { let p = read(c@pos); if (p <= len(s)) { read(element(s, p)) } else { u8(0) } }
fn main() -> unit { let a = Array<u8,5>{u8(3), u8(1), u8(4), u8(1), u8(5)};  let g = Cur { pos: usize(2), n: usize(5) }; let x = loan_read(a) { |r| loan_write(g) { |z| f(array_span(r), z) } }; assert(x == u8(4)); unit }
