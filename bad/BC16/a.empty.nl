unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
fn bad(s: span<write,u8>) -> u8 {
    x_clear(s)
}
fn main() -> unit { unit }
