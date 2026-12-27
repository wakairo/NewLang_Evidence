struct Swap { front: HeapArray<u8>, back: HeapArray<u8>, turns: u8 }
fn flip(s: Swap, really: bool) -> Swap {
    let Swap { front, back, turns } = s;
    let next = if (turns < u8(100)) { turns + u8(1) } else { turns };
    if (really) { Swap { front: back, back: front, turns: next } } else {
        Swap { front: front, back: back, turns: turns }
    }
}
fn stamp(s: ref<write,Swap>, v: u8) -> unit {
    let f = array_span(s@front);
    if (usize(0) < len(f)) { store(element(f, usize(0)), v) } else { unit }
}
fn run(again: bool) -> u8 {
    let a = match try_heap_array<u8>(usize(1)) { Some(v) => { v }, None => { return u8(0); } };
    let b = match try_heap_array<u8>(usize(1)) { Some(v) => { v }, None => { release_heap(a); return u8(0); } };
    let s0 = Swap { front: a, back: b, turns: u8(0) };
    loan_write(s0) { |w| stamp(w, u8(11)) };
    let s1 = flip(s0, true);
    loan_write(s1) { |w| stamp(w, u8(22)) };
    let s2 = flip(s1, again);
    let v = loan_read(s2) { |r|
        let f = array_span(r@front);
        let g = array_span(r@back);
        if (usize(0) < len(f)) {
            if (usize(0) < len(g)) {
                let x = read(element(f, usize(0)));
                let y = read(element(g, usize(0)));
                if (x > y) { x - y } else { read(r@turns) }
            } else { u8(200) }
        } else { u8(201) }
    };
    let Swap { front, back, turns } = s2;
    release_heap(front);
    release_heap(back);
    v
}
fn main() -> unit {
    let a = run(false);
    assert(a == u8(11));
    let b = run(true);
    assert(b == u8(2));
}
