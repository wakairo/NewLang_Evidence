struct R { a: u64 }
struct Owner { at: ptr<R>, room: Allocation, life: LifetimeDomain }
struct Pair { a1: ptr<R>, a2: Allocation, a3: LifetimeDomain, s1: ptr<R>, s2: Allocation, s3: LifetimeDomain }
fn f(a: Owner, c: bool) -> Owner { if (c) { let Owner { at, room, life } = a; Owner { at: at, room: room, life: life } } else { a } }
