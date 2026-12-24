fn relay(g: OneBacking) -> OneBacking { g }
fn main() -> unit { let g = match try_allocate_one<u8>() { None => { return unit; }, Some(p) => { p }, }; relay(g); unit }
