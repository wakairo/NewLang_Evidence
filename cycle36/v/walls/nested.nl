// 断られる: PRODUCT-MEMBER-TYPE。`at` を HeapArray<u64> だけにした Owner なら受理される(nested-heap.nl)。
struct R { a: u64 }
struct Owner { at: ptr<R>, room: Allocation, life: LifetimeDomain }
struct Pair { a: Owner, s: Owner }
fn mk(a: Owner, s: Owner) -> Pair { Pair { a: a, s: s } }
