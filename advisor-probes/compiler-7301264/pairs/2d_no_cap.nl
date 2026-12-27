fn f(a: span<read,u8>, w: usize, h: usize, x: usize, y: usize) -> u8 { if (w == usize(0) || len(a) % w != usize(0)) { return u8(0); } else { unit }; if (x < w && y < len(a) / w) { read(element(a, y * w + x)) } else { u8(0) } }
fn main() -> unit { unit }
