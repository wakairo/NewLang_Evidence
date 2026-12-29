struct Pile { data: HeapArray<u8>, used: usize }
fn grow(p: ref<write,Pile>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => { release_heap(replace(p@data, big)); store(p@used, usize(0)); true },
    }
}
fn wipe(p: ref<write,Pile>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => { release_heap(big); store(p@used, usize(0)); true },
    }
}
fn push(p: ref<write,Pile>, x: u8) -> bool {
    let used = read(p@used);
    let room = { let s = array_span(p@data); len(s) };
    if (used >= room) { if (!wipe(p, usize(64))) { return false; } else { unit } } else { unit };
    let at = read(p@used);
    let s = array_span(p@data);
    if (at >= len(s)) { return false; } else { unit };
    store(element(s, at), x);
    store(p@used, at + usize(1));
    true
}
fn put1(p: ref<write,Pile>, x: u8) -> bool {
    let a = push(p, x);
    let b = push(p, x);
    let c = push(p, x);
    a && b && c
}
fn put2(p: ref<write,Pile>, x: u8) -> bool {
    let a = put1(p, x);
    let b = put1(p, x);
    let c = put1(p, x);
    a && b && c
}
fn put3(p: ref<write,Pile>, x: u8) -> bool {
    let a = put2(p, x);
    let b = put2(p, x);
    let c = put2(p, x);
    a && b && c
}
fn put4(p: ref<write,Pile>, x: u8) -> bool {
    let a = put3(p, x);
    let b = put3(p, x);
    let c = put3(p, x);
    a && b && c
}
fn put5(p: ref<write,Pile>, x: u8) -> bool {
    let a = put4(p, x);
    let b = put4(p, x);
    let c = put4(p, x);
    a && b && c
}
fn put6(p: ref<write,Pile>, x: u8) -> bool {
    let a = put5(p, x);
    let b = put5(p, x);
    let c = put5(p, x);
    a && b && c
}
fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(first) => {
            let q = Pile { data: first, used: usize(0) };
            let ok = loan_write(q) { |w| put6(w, u8(1)) };
            let Pile { data, used } = q;
            release_heap(data)
        },
    }
}
