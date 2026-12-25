fn is_char(c: u32) -> bool {
    c < u32(4294967294)
}
fn main() -> unit {
    let r = is_char(u32(65));
    unit
}
