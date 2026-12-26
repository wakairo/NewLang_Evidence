fn f(s: span<write,usize>, t: span<read,u8>, c: bool) -> u8 {
 if (usize(1) < len(s)) { let x = read(element(s, usize(0)));
  if (x < len(t)) { if (c) { swap(element(s, usize(0)), element(s, usize(1))); } else { unit }; read(element(t, read(element(s, usize(0))))) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }
