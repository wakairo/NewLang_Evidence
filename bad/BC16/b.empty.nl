unchecked extern(c) fn x_clear(s: span<write,u8>) -> unit;
fn bad(s: span<write,u8>) -> u8 {
    let r = x_clear(s);
    r
}
fn main() -> unit { unit }
