// SPAN-SUBSPAN-BOUNDS
fn z(s: span<read,u8>) -> usize { let n = blanks(s); len(subspan(s, usize(0), n)) }
