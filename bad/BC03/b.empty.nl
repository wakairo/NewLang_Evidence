unchecked extern(c) fn x_pick(n: usize) -> usize;
fn bad(s: span<read,u8>) -> u8 {
    let i = x_pick(len(s));
    read(element(s, i))
}
fn main() -> unit { unit }
