struct State { whave: usize, wnext: usize }

fn copy_part(from: ref<read,Array<u8,16>>, start: usize, to: ref<write,Array<u8,16>>, at: usize, n: usize) -> unit {
    let w = array_span(from);
    let d = array_span(to);
    loop (i = usize(0), p = start, q = at) {
        if (i < n) {
            if (p >= usize(16)) { return unit; } else { unit };
            if (q >= usize(16)) { return unit; } else { unit };
            store(element(d, q), read(element(w, p)));
            continue(i + usize(1), p + usize(1), q + usize(1));
        } else { return unit; }
    }
}

fn get_dictionary(st: ref<read,State>, window: ref<read,Array<u8,16>>, dictionary: ref<write,Array<u8,16>>) -> usize {
    let have = read(st@whave);
    let next = read(st@wnext);
    if (have > usize(16)) { return usize(0); } else { unit };
    if (next > have) { return usize(0); } else { unit };
    let tail = have - next;
    copy_part(window, next, dictionary, usize(0), tail);
    copy_part(window, usize(0), dictionary, tail, next);
    have
}

fn main() -> unit {
    let w = Array<u8,16>{u8(3), u8(1), u8(2), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let d = Array<u8,16>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let st = State { whave: usize(3), wnext: usize(1) };
    let n = loan_read(st) { |s| loan_read(w) { |p| loan_write(d) { |q| get_dictionary(s, p, q) } } };
    assert(n == usize(3));
    let last = loan_read(d) { |q| read(element(array_span(q), usize(2))) };
    assert(last == u8(3));
    unit
}
