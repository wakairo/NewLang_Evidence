// P13-JOIN-PRECISION
fn z(s: span<read,u8>, t: span<read,u8>, c: bool) -> usize { let u = if (c) { s } else { t }; len(u) }
