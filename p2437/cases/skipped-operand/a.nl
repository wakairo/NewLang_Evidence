fn g(i: usize) -> bool { let work = Array<u8,4>{u8(1),u8(1),u8(1),u8(1)}; loan_write(work) { |w| let s = array_span(w); let o = u8(1);
 o == u8(2) && i < len(s) && read(element(s, i)) == u8(3) } }
fn main() -> unit { let q = g(usize(2)); let r = g(usize(9)); unit }
