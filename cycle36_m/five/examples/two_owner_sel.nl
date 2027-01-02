struct R { a: u64 }
struct Owner { at: ptr<R>, room: Allocation, life: LifetimeDomain }
struct Pair { a1: ptr<R>, a2: Allocation, a3: LifetimeDomain, s1: ptr<R>, s2: Allocation, s3: LifetimeDomain }
fn done(o: Owner) -> unit { let Owner { at, room, life } = o; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let r = erase_slot<R>(e); finalize_domain(life); deallocate(room, r) }
fn f(a: Owner, s: Owner, c: bool) -> Owner { if (c) { done(a); s } else { done(s); a } }
