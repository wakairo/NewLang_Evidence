unchecked extern(c) fn x_ready() -> bool;
fn bad(x: u8) -> u8 {
    assert(x_ready());
    x
}
fn main() -> unit {
    let r = bad(u8(1));
}
