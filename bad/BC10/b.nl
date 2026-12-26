unchecked extern(c) fn x_two(a: i32, b: u8) -> i32;
fn bad(a: i32) -> i32 { x_two(a, a) }
fn main() -> unit {
    let r = bad(i32(1));
}
