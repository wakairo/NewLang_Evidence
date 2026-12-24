fn copy(from: ref<read,Array<u8,8>>, to: ref<write,Array<u8,8>>, have: usize, next: usize) -> unit {
    if (have > usize(8)) { return unit; } else { unit };
    if (next > have) { return unit; } else { unit };
    let tail = have - next;
    loop (i = usize(0)) {
        if (i < tail) { store(element(array_span(to), i), read(element(array_span(from), next + i))); continue(i + usize(1)); } else { break unit; }
    };
    loop (j = usize(0)) {
        if (j < next) {
            store(element(array_span(to), tail + j), read(element(array_span(from), j)));
            continue(j + usize(1));
        } else { return unit; }
    }
}

fn main() -> unit { unit }
