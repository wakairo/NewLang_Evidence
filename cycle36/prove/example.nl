// A guarded addition of two u8, and an assert on its result.
fn add(a: u8, b: u8, on: bool) -> u8 {
    if (on && a <= u8(255) - b) { let c = a + b; assert(c >= u8(50)); c - u8(50) } else { a }
}
export(c) fn go(a: u8, b: u8, on: bool) -> u8 { add(a, b, on) }
