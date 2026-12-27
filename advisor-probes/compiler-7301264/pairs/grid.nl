fn f(a: span<read,u8>, w: usize, h: usize, x: usize, y: usize) -> u8 { if (w > usize(1000) || h > usize(1000)) { return u8(0); } else { unit }; if (len(a) != w * h) { return u8(0); } else { unit }; if (x < w && y < h) { read(element(a, y * w + x)) } else { u8(0) } }
fn main() -> unit { unit }
