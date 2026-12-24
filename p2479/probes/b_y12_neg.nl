fn f(g: OneBacking) -> OneBacking { let h = match try_allocate_one<u16>() { None => { return g; }, Some(p) => { p }, }; g }
fn main() -> unit { unit }
