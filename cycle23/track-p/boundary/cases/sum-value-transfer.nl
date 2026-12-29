struct Pile { data: HeapArray<u8>, used: usize }
fn grow(p: ref<write,Pile>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => { release_heap(replace(p@data, big)); store(p@used, usize(0)); true },
    }
}
fn outer(p: ref<write,Pile>, n: usize) -> bool { grow(p, n) }
fn size(p: ref<read,Pile>) -> usize { let s = array_span(p@data); len(s) }
fn two(p: ref<write,Pile>, q: ref<write,Pile>, n: usize) -> bool { let a = grow(p, n); let b = grow(q, n); a && b }

sum Shelf { Empty, Held(Pile), }
fn keep(n: usize) -> Shelf {
    match try_heap_array<u8>(n) {
        None => { Shelf::Empty },
        Some(data) => { Shelf::Held(Pile { data: data, used: usize(7) }) },
    }
}
fn dispose(s: Shelf) -> unit {
    match s {
        Empty => { unit },
        Held(q) => { let Pile { data, used } = q; release_heap(data) },
    }
}

fn main() -> unit {
    match keep(usize(8)) {
        Empty => { unit },
        Held(q) => {
            let changed = loan_write(q) { |p| outer(p, usize(1)) };
            let n = loan_read(q) { |p| size(p) };
            if (changed) { assert(n == usize(1)); } else { assert(n == usize(8)); };
            dispose(Shelf::Held(q))
        },
    }
}
