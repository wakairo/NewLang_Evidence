fn bad(x: u8) -> u8 {
    let s = Option<HeapArray<u8>>::None;
    x
}
fn main() -> unit {
    let r = bad(u8(1));
}
