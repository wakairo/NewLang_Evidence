unchecked extern(c) fn x_level() -> i32;
fn bad(x: i32) -> u8 {
    let v = x_level();
    u8(v)
}
fn main() -> unit {
    let r = u16(bad(i32(1)));
}
