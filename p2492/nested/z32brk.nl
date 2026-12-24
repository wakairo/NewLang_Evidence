struct State { whave: usize, wnext: usize }

fn get_dictionary(st: ref<read,State>, window: ref<read,Array<u8,16>>, dictionary: ref<write,Array<u8,16>>) -> usize {
    let have = read(st@whave);
    let next = read(st@wnext);
    if (have > usize(16)) { return usize(0); } else { unit };
    if (next > have) { return usize(0); } else { unit };
    let w = array_span(window);
    let d = array_span(dictionary);
    let tail = have - next;
    loop (i = usize(0)) {
        if (i < tail) {
            store(element(d, i), read(element(w, next + i)));
            continue(i + usize(1));
        } else { break unit; }
    };
    loop (j = usize(0)) {
        if (j < next) {
            store(element(d, tail + j), read(element(w, j)));
            continue(j + usize(1));
        } else { return have; }
    }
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
