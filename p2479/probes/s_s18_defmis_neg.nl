struct S { a: Allocation, s: Storage }
fn use(x: S, y: S) -> unit { let S { a, s } = x; let a1 = a; let s1 = s; { let S { a, s } = y; deallocate(a1, s); deallocate(a, s1) } }
fn main() -> unit { let x = match try_allocate_one<u8>() { None => { return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; S { a: allocation, s: raw } }, }; let y = match try_allocate_one<u8>() { None => { let S { a, s } = x; deallocate(a, s); return unit; }, Some(g) => { let OneBacking { allocation, raw } = g; S { a: allocation, s: raw } }, }; use(x, y) }
