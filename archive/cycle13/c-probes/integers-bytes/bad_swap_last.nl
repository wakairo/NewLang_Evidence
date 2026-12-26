fn f(s: span<write,usize>, t: span<read,u8>, c: bool) -> u8 {
 if (usize(0) < len(s)) { let l = len(s) - usize(1); let x = read(element(s, usize(0)));
  if (x < len(t)) { if (c) { swap(element(s, usize(0)), element(s, l)); } else { unit }; read(element(t, read(element(s, usize(0))))) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }
