fn first_is(s: Option<span<read,u8>>, c: u8) -> bool {
    match s { None => { false }, Some(v) => { if (usize(0) < len(v)) { let x = read(element(v, usize(0))); x == c } else { false } }, }
}
fn main() -> unit { let r = first_is(Option<span<read,u8>>::None, u8(1)); if (r) { assert(false) } else { unit }; unit }
