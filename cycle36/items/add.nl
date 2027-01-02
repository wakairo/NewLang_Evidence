fn add(a: u8, b: u8) -> u8 {
    if (a <= u8(100) && b <= u8(100)) {
        let c = a + b; assert(c <= u8(200)); c
    } else { u8(0) }
}
export(c) fn go(a: u8, b: u8) -> u8 { add(a, b) }
fn main() -> unit { unit }
