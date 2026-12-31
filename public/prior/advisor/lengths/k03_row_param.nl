fn at(s: span<read,u8>, row: usize, col: usize) -> u8 { if (row < usize(4) && col < usize(4)) { let k = row * usize(4) + col; if (k < len(s)) { read(element(s, k)) } else { u8(0) } } else { u8(0) } }
fn main() -> unit { unit }
