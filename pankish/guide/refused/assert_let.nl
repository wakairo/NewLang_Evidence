// ACCEPTED
fn z(s: span<read,u8>, i: usize) -> u8 { let n = len(s); assert(i < n); read(element(s, i)) }
