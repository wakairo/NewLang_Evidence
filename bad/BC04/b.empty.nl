unchecked extern(c) fn x_pick(n: usize) -> usize;
fn bad(s: span<read,u8>) -> u8 {
    let i = x_pick(len(s));
    if (i > len(s)) { return u8(0); } else { };
    read(element(s, i))
}
fn main() -> unit { unit }
