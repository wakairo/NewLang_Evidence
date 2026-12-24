fn grab() -> OneBacking { match try_allocate_one<u16>() { None => { return unit; }, Some(p) => { p }, } }
fn main() -> unit { unit }
