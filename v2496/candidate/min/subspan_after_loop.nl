fn copy(from: ref<read,Array<u8,8>>, to: ref<write,Array<u8,8>>, have: usize, next: usize) -> unit {
    if (have > usize(8)) { return unit; } else { unit };
    if (next > have) { return unit; } else { unit };
    let tail = have - next;
    loop (i = usize(0)) {
        if (i < tail) { continue(i + usize(1)); } else {
            if (next == usize(0)) { return unit; } else { unit };
            store(element(array_span(to), tail), u8(1));
            return unit;
        }
    }
}

fn main() -> unit { unit }
