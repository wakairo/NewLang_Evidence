unchecked extern(c) fn x_pick(n: usize) -> usize;
fn choose(n: usize) -> usize { x_pick(n) }
fn bad(s: span<read,u8>) -> u8 {
    let i = choose(len(s));
    return read(element(s, i));
}
fn main() -> unit { unit }
