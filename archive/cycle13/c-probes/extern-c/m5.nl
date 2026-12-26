extern(c) type S;
unchecked extern(c) fn f(a: ref<write,usize>) -> unit;
fn g(t: span<read,u8>) -> u8 { let i = usize(0); if (i < len(t)) { loan_write(i) { |r| f(r); }; read(element(t, i)) } else { u8(0) } }
