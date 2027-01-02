fn rel(g: OneBacking) -> unit { let OneBacking { allocation: m, raw } = g; deallocate(m, raw) }
export(c) fn go() -> u8 { match try_allocate_one<u32>() { None => { u8(0) }, Some(g) => { rel(g); u8(1) }, } }
fn main() -> unit { unit }
