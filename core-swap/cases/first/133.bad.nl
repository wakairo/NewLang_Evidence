fn is_char(c: u32) -> bool {
    c < u32(u16(65534))
}
fn main() -> unit {
    let r = is_char(u32(65));
    unit
}
