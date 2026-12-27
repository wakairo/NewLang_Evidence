struct Both { allocation: Allocation, raw: Storage }
struct Counted { owner: Allocation, count: usize }
struct Life { life: LifetimeDomain, n: u8 }
struct Lease { region: LifetimeDomain, allotment: Allocation, place: ptr<u8> }
fn work(n: usize) -> unit { match try_allocate_one<u8>() { None => { unit }, Some(grant) => { let OneBacking { allocation: a, raw: r } = grant; let t = Counted { owner: a, count: n }; let m = loop (i = usize(0), c = t) { if (i < n) { let Counted { owner: o, count: q } = c; continue(i + usize(1), Counted { owner: o, count: i }); } else { break c; } }; let Counted { owner: a2, count: q } = m; deallocate(a2, r); unit } } }
fn main() -> unit { work(usize(0)); work(usize(3)); }
