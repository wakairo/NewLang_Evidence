fn first_is(s: Option<span<read,u8>>, c: u8) -> bool {
    if (usize(0) < len(s)) { let x = read(element(s, usize(0))); x == c } else { false }
}
fn main() -> unit { unit }
