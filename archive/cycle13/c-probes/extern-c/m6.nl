extern(c) type S;
unchecked extern(c) fn f(a: usize) -> usize;
fn g(t: span<read,u8>) -> u8 { let i = f(len(t)); read(element(t, i)) }
