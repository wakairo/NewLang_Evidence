struct Pager { data: HeapArray<u8>, page: usize, size: usize, moves: u8, dirty: bool }
fn set_flag(f: ref<write,bool>, on: bool) -> unit { store(f, on) }
fn clear_page(p: ref<write,Pager>) -> bool {
    let s = array_span(p@data);
    if (read(p@size) <= len(s)) {
        set_flag(p@dirty, true);
        let page = subspan(s, usize(0), read(p@size));
        loop (i = usize(0)) {
            if (i < len(page)) { store(element(page, i), u8(32)); continue(i + usize(1)); } else { break unit; }
        };
        set_flag(p@dirty, false);
        true
    } else { false }
}
fn run(size: usize) -> u32 {
    let b = match try_heap_array<u8>(usize(5)) { Some(v) => { v }, None => { return u32(1); } };
    let p = Pager { data: b, page: usize(0), size: size, moves: u8(0), dirty: true };
    let ok = loan_write(p) { |w| clear_page(w) };
    let t = loan_read(p) { |r|
        let s = array_span(r@data);
        loop (i = usize(0), t = u32(0)) {
            if (i < len(s)) {
                if (t < u32(1000)) { continue(i + usize(1), t + u32(read(element(s, i)))); } else { break t; }
            } else { break t; }
        }
    };
    let Pager { data, page, size: kept, moves, dirty } = p;
    release_heap(data);
    if (dirty) { u32(2) } else { t }
}
fn main() -> unit {
    let a = run(usize(3));
    assert(a == u32(96));
    let b = run(usize(6));
    assert(b == u32(2));
}
