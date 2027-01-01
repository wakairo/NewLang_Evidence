struct Out { kind: u64, a: u64, b: u64 }
struct Route { port: u64, weight: u64, hits: u64 }
struct Owner { at: HeapArray<Route> }
sum Hold { Empty, One(Owner), }
fn open(p: u64, w: u64) -> Hold {
    match try_heap_array<Route>(usize(1)) { None => { Hold::Empty }, Some(g) => { Hold::One(Owner { at: g }) }, }
}
fn shut(o: Owner) -> unit { let Owner { at } = o; release_heap(at) }
fn drop(h: Hold) -> unit { match h { Empty => { unit }, One(o) => { shut(o) }, } }
unchecked extern(c) fn host_get(i: u64) -> u64;
fn hit(o: ref<write,Owner>, v: u64) -> unit { let s = array_span(o@at); if (usize(0) < len(s)) { let e = element(s, usize(0)); store(e@hits, v); } else { unit } }
fn serve(o: Owner, m: u64) -> unit {
    loan_write(o) { |w| loop (i = u64(0)) { if (i >= m) { break unit; } else { unit }; hit(w, host_get(i)); continue(i + u64(1)); } };
    shut(o)
}
export(c) fn pilot_main() -> unit {
    let n = host_get(u64(0)); let m = if (n > u64(1000)) { u64(1000) } else { n };
    match open(u64(1), u64(2)) { Empty => { unit }, One(o) => { serve(o, m) }, }
}
