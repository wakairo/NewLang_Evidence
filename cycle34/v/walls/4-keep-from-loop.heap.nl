struct Route { port: u64, weight: u64, hits: u64 }
struct Held { at: HeapArray<Route> }
unchecked extern(c) fn host_get(i: u64) -> u64;
fn renew(h: ref<write,Held>) -> unit {
    match try_heap_array<Route>(usize(1)) { None => { unit }, Some(n) => { release_heap(replace(h@at, n)) }, }
}
export(c) fn pilot_main() -> unit {
    let n = host_get(u64(0)); let m = if (n > u64(1000)) { u64(1000) } else { n };
    let first = match try_heap_array<Route>(usize(1)) { None => { return unit; }, Some(x) => { x }, };
    let held = Held { at: first };
    loan_write(held) { |h| loop (i = u64(0)) { if (i >= m) { break unit; } else { unit }; renew(h); continue(i + u64(1)); } };
    let Held { at } = held;
    release_heap(at)
}
