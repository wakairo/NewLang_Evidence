struct Ratio { data: HeapArray<u32>, div: u32, hits: u32, last: u32 }
fn divide(t: ref<write,Ratio>, x: u32) -> u32 {
    if (read(t@div) != u32(0)) {
        store(t@last, x);
        store(t@hits, u32(7));
        x / read(t@div)
    } else { u32(0) }
}
fn run(d: u32) -> u32 {
    match try_heap_array<u32>(usize(1)) {
        None => { u32(1) },
        Some(b) => {
            let t = Ratio { data: b, div: d, hits: u32(0), last: u32(0) };
            let q = loan_write(t) { |w| divide(w, u32(100)) };
            let Ratio { data, div, hits, last } = t;
            release_heap(data);
            if (q < u32(1000)) { if (hits < u32(1000)) { q + hits } else { u32(2) } } else { u32(3) }
        },
    }
}
fn main() -> unit {
    let a = run(u32(8));
    assert(a == u32(19));
    let b = run(u32(0));
    assert(b == u32(0));
}
