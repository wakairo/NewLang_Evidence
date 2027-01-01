struct Out { kind: u64, a: u64, b: u64 }
struct Route { port: u64, weight: u64, hits: u64 }
struct Owner { at: HeapArray<Route> }
sum Hold { Empty, One(Owner), }
fn open(p: u64, w: u64) -> Hold {
    match try_heap_array<Route>(usize(1)) { None => { Hold::Empty }, Some(g) => { Hold::One(Owner { at: g }) }, }
}
fn shut(o: Owner) -> unit { let Owner { at } = o; release_heap(at) }
fn drop(h: Hold) -> unit { match h { Empty => { unit }, One(o) => { shut(o) }, } }
fn take_one(h: Hold, n: Hold, p: u64) -> Hold { if (p == u64(1)) { drop(h); return n; } else { unit }; drop(n); h }
fn main() -> unit { unit }
