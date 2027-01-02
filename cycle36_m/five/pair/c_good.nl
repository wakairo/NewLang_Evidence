struct G { a: Allocation, r: Storage }
fn rel(g: G) -> unit { let G { a, r } = g; deallocate(a, r) }
export(c) fn go() -> u8 { match try_allocate_one<u32>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation: m, raw } = g; match try_allocate_one<u32>() { None => { deallocate(m, raw); u8(0) }, Some(h) => { let OneBacking { allocation: n, raw: q } = h; rel(G { a: m, r: raw }); rel(G { a: n, r: q }); u8(1) }, } }, } }
fn main() -> unit { unit }
