fn early(n: usize, stop: usize) -> usize {
    match try_heap_array<u32>(n) {
        None => { return usize(600); },
        Some(b) => {
            loop (i = usize(0)) {
                if (i == stop) {
                    release_heap(b);
                    return i;
                } else { };
                let more = loan_write(b) { |w|
                    let s = array_span(w);
                    if (i < len(s)) { store(element(s, i), u32(1)); true } else { false }
                };
                if (more) {
                    if (i < usize(1000)) { continue(i + usize(1)); } else { break unit; }
                } else { break unit; }
            };
            release_heap(b);
            usize(500)
        },
    }
}

fn main() -> unit {
    let at_once = early(usize(3), usize(0));
    let midway = early(usize(3), usize(2));
    let full = early(usize(3), usize(9));
    if (at_once != usize(600)) { assert(at_once == usize(0)); } else { };
    if (midway != usize(600)) { assert(midway == usize(2)); } else { };
    if (full != usize(600)) { assert(full == usize(500)); } else { };
    unit
}
