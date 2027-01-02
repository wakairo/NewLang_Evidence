struct N { k: u8 }
export(c) fn go(c: bool) -> u8 { match try_allocate_one<N>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation: a, raw: w } = g; deallocate(if (c) { a } else { a }, w); u8(5) }, } }
fn main() -> unit { unit }
