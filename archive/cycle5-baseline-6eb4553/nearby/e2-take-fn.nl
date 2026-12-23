struct Node { p: u8, q: u8 }
fn f() -> unit { match try_allocate_one<Node>() { None => { unit }, Some(g0) => { let life = lifetime_domain(); let OneBacking { allocation, raw } = g0; let v0 = into_slot<Node>(raw); let p0 = loan_read(life) { |s| initialize(v0, Node { p: u8(1), q: u8(2) }, s) }; let e0 = loan_exclusive_read(life) { |z| let (old, empty) = take(p0, z); let x = old@q; assert(x == u8(2)); empty }; let f0 = erase_slot<Node>(e0); deallocate(allocation, f0); finalize_domain(life); unit }, } }
fn main() -> unit { f(); unit }
