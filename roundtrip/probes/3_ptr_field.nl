struct Color { fmt: Option<ptr<u8>>, range: usize }
fn wide(src: ref<read,Color>, bcnt: usize) -> bool { read(src@range) > bcnt }
fn main() -> unit { let c = Color { fmt: Option<ptr<u8>>::None, range: usize(1) }; let b = loan_read(c) { |r| wide(r, usize(1)) }; unit }
