struct Node { p: u8, q: u8 }
fn h() -> unit { match try_allocate_one<Node>() { None => { unit }, Some(g0) => { let life = lifetime_domain(); let OneBacking { allocation, raw } = g0; let al0 = allocation; let v0 = into_slot<Node>(raw); let p0 = loan_read(life) { |s| initialize(v0, Node { p: u8(1), q: u8(2) }, s) }; let x0 = loan_read(life) { |s| let r = ref_from_ptr(read, p0, s); read(r@p) }; assert(x0 == u8(1)); let e0 = loan_exclusive_read(life) { |z| destroy(p0, z) }; let f0 = erase_slot<Node>(e0); deallocate(al0, f0); finalize_domain(life); unit }, } }
fn f(n: usize) -> usize { loop (i = usize(0)) { if (i < n) { h(); continue(i + usize(1)); } else { break i; } } }
fn main() -> unit { let r = f(usize(0)); assert(r == usize(0)); unit }
