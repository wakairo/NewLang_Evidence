sum Edit { Keep, Clear, Fill(u16), }
fn apply(d: HeapArray<u16>, e: Edit) -> HeapArray<u16> {
    match e {
        Keep => { d },
        Clear => {
            loan_write(d) { |w| paint(array_span(w), u16(0)) };
            d
        },
        Fill(v) => {
            loan_write(d) { |w| paint(array_span(w), v) };
            d
        },
    }
}
fn paint(s: span<write,u16>, v: u16) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) { store(element(s, i), v); continue(i + usize(1)); } else { break unit; }
    }
}
fn last(d: HeapArray<u16>) -> u16 {
    let v = loan_read(d) { |r|
        let s = array_span(r);
        let n = len(s);
        if (n > usize(0)) { read(element(s, n - usize(1))) } else { u16(1) }
    };
    release_heap(d);
    v
}
fn run(a: Edit, b: Edit) -> u16 {
    match try_heap_array<u16>(usize(5)) {
        None => { u16(2) },
        Some(d) => {
            let once = apply(d, a);
            let again = apply(once, b);
            last(again)
        },
    }
}
fn main() -> unit {
    let x = run(Edit::Fill(u16(500)), Edit::Keep);
    assert(x == u16(500));
    let y = run(Edit::Fill(u16(500)), Edit::Clear);
    assert(y == u16(0));
    let z = run(Edit::Keep, Edit::Fill(u16(9)));
    assert(z == u16(9));
}
