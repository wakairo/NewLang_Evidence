unchecked extern(c) fn f(s: span<write,usize>) -> unit;
fn g(s: span<write,usize>, t: span<read,u8>) -> u8 { if (usize(0) < len(s)) { let x = read(element(s, usize(0))); if (x < len(t)) { f(s); read(element(t, read(element(s, usize(0))))) } else { u8(0) } } else { u8(0) } }
