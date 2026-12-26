struct Color { next: u64, prev: u64, fmt: u64, offt: i64, range: usize, val: i64, str: u64, invert: i32 }
fn wide(src: ref<read,Color>, bcnt: usize) -> bool { read(src@range) > bcnt }
fn main() -> unit { let c = Color { next: u64(0), prev: u64(0), fmt: u64(0), offt: i64(0), range: usize(1), val: i64(0), str: u64(0), invert: i32(0) }; let b = loan_read(c) { |r| wide(r, usize(1)) }; unit }
