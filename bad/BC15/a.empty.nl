unchecked extern(c) fn x_pick(n: usize) -> usize;
fn bad(s: span<read,u8>) -> u8 {
    assert(x_pick(len(s)) < len(s));
    u8(0)
}
fn main() -> unit { unit }
