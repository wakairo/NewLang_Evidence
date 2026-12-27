struct Slot { index: usize, weight: u32, live: bool }
fn read_slot(slots: span<write,Slot>, data: span<read,u8>, which: usize) -> u8 {
    if (which < len(slots)) {
        let e = element(slots, which);
        if (read(e@index) < len(data)) {
            store(e@weight, u32(6));
            store(e@live, true);
            read(element(data, read(e@index)))
        } else { u8(250) }
    } else { u8(251) }
}
fn run(which: usize) -> u8 {
    let slots = match try_heap_array<Slot>(usize(2)) { Some(v) => { v }, None => { return u8(252); } };
    let text = Array<u8,3>{u8(21), u8(22), u8(23)};
    let got = loan_write(slots) { |w|
        let s = array_span(w);
        store(element(s, usize(0)), Slot { index: usize(2), weight: u32(0), live: false });
        store(element(s, usize(1)), Slot { index: usize(3), weight: u32(0), live: false });
        loan_read(text) { |t| read_slot(s, array_span(t), which) }
    };
    release_heap(slots);
    got
}
fn main() -> unit {
    let a = run(usize(0));
    assert(a == u8(23));
    let b = run(usize(1));
    assert(b == u8(250));
    let c = run(usize(2));
    assert(c == u8(251));
}
