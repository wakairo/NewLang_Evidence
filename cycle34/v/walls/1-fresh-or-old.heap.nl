struct Out { kind: u64, a: u64, b: u64 }
struct Route { port: u64, weight: u64, hits: u64 }
struct Owner { at: HeapArray<Route> }
sum Hold { Empty, One(Owner), }
fn open(p: u64, w: u64) -> Hold {
    match try_heap_array<Route>(usize(1)) { None => { Hold::Empty }, Some(g) => { Hold::One(Owner { at: g }) }, }
}
fn shut(o: Owner) -> unit { let Owner { at } = o; release_heap(at) }
fn drop(h: Hold) -> unit { match h { Empty => { unit }, One(o) => { shut(o) }, } }
fn renew(old: Hold, p: u64) -> Hold { match open(p, p) { Empty => { old }, One(n) => { drop(old); Hold::One(n) }, } }
fn main() -> unit { unit }
