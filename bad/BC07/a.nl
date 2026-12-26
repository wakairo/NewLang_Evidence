unchecked extern(c) fn x_level() -> i32;
fn bad(x: i32) -> i32 { x_level() + i32(1) }
fn main() -> unit {
    let r = bad(i32(1));
}
