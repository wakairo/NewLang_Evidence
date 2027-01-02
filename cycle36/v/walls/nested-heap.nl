// 受理される。入替えも書ける。
struct Owner { at: HeapArray<u64>, k: u64 }
struct Pair { a: Owner, s: Owner }
fn mk(a: Owner, s: Owner) -> Pair { Pair { a: a, s: s } }
fn exchange(a: Owner, s: Owner, c: bool) -> Pair { if (c) { mk(s, a) } else { mk(a, s) } }
