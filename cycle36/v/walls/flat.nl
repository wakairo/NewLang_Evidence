// 断られる: P13-JOIN-PRECISION。2つの道の中身が同じでも断る。
struct R { a: u64 }
struct Owner { at: ptr<R>, room: Allocation, life: LifetimeDomain }
struct Pair { a1: ptr<R>, a2: Allocation, a3: LifetimeDomain, s1: ptr<R>, s2: Allocation, s3: LifetimeDomain }
fn mk(a: Owner, s: Owner) -> Pair {
    let Owner { at: a1, room: a2, life: a3 } = a; let Owner { at: s1, room: s2, life: s3 } = s;
    Pair { a1: a1, a2: a2, a3: a3, s1: s1, s2: s2, s3: s3 }
}
fn same(a: Owner, s: Owner, c: bool) -> Pair { if (c) { mk(a, s) } else { mk(a, s) } }
