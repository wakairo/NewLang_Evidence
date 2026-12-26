sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn bad(x: u8) -> u8 {
    let s = Sent::Done(usize(1));
    x
}
fn main() -> unit {
    let r = bad(u8(1));
}
