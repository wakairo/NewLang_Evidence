struct S { a: Allocation, s: Storage }
fn use(x: S) -> S { let S { a, s } = x; let q = into_slot<u32>(s); S { a: a, s: erase_slot<u32>(q) } }
fn main() -> unit { let x = match try_allocate_one<u8>() { None => { return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; S { a: allocation, s: raw } }, }; let S { a, s } = use(x); deallocate(a, s) }
