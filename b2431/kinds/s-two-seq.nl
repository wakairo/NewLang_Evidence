struct C { v: u8, w: u8 }
sum S { A, B(u8) }
fn get(r: ref<read,u8>) -> u8 { read(r) }
fn put(r: ref<write,u8>, v: u8) -> unit { store(r, v); unit }
fn mk(c: bool) -> S { if (c) { S::B(u8(3)) } else { S::A } }
fn b3() -> S { S::B(u8(3)) }
fn f(c: bool) -> u8 { let a = match try_allocate_one<C>() { None => { u8(3) }, Some(g) => { let OneBacking { allocation, raw } = g; let al = allocation; let e = into_slot<C>(raw); let life = lifetime_domain(); let p = loan_read(life) { |k| initialize(e, C { v: u8(3), w: u8(4) }, k) }; let o = loan_read(life) { |k| let r = ref_from_ptr(read, p, k); read(r@v) }; let e2 = loan_exclusive_read(life) { |z| destroy(p, z) }; let raw2 = erase_slot<C>(e2); finalize_domain(life); deallocate(al, raw2); o }, }; match try_allocate_one<C>() { None => { a }, Some(g) => { let OneBacking { allocation, raw } = g; let al = allocation; let e = into_slot<C>(raw); let life = lifetime_domain(); let p = loan_read(life) { |k| initialize(e, C { v: u8(3), w: u8(4) }, k) }; let o = loan_read(life) { |k| let r = ref_from_ptr(read, p, k); read(r@v) }; let e2 = loan_exclusive_read(life) { |z| destroy(p, z) }; let raw2 = erase_slot<C>(e2); finalize_domain(life); deallocate(al, raw2); o }, } }
fn main() -> unit { let o = f(true); assert(o == u8(3)); unit }
