// ACCEPTED
fn y(a: span<read,u8>, b: span<read,u8>) -> bool { len(a) < len(b) }
fn z(a: span<read,u8>, b: span<read,u8>) -> bool { y(b, a) }
