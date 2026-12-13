fn pick(short: bool, one: u8, two: u8) -> u8 {
    if (short) { { return one; } } else { { return two; } }
}
fn main() -> unit {
    let first = usize(3) < usize(8);
    let second = usize(8) < usize(3);
    let one = pick(first, u8(229), u8(61));
    let two = pick(second, u8(229), u8(61));
    unit
}
