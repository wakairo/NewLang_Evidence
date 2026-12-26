unchecked extern(c) fn x_pick(n: usize) -> usize;
fn bad(s: span<read,u8>) -> u8 {
    read(element(s, x_pick(len(s))))
}
fn main() -> unit { unit }
