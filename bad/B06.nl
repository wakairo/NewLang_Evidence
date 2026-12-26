fn work(x: u8) -> usize {
    loop (i = usize(0)) {
        if (i < usize(3)) {
            match try_heap_array<u8>(usize(2)) {
                None => { return i; },
                Some(tmp) => {
                    loan_write(tmp) { |w| put(array_span(w), usize(0), x) };
                    continue(i + usize(1));
                },
            }
        } else { return i; }
    }
}
fn put(s: span<write,u8>, i: usize, v: u8) -> unit {
    if (i < len(s)) { store(element(s, i), v) } else { unit }
}
fn main() -> unit {
    let r = work(u8(7));
    unit
}
