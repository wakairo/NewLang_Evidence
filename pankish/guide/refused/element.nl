// SPAN-ELEMENT-BOUNDS
fn z(s: span<read,u8>, i: usize) -> u8 { read(element(s, i)) }
