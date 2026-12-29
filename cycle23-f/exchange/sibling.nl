struct Bin { data: HeapArray<usize>, mark: usize }

fn seed(t: ref<write,Bin>) -> unit {
    let s = array_span(t@data);
    if (usize(0) < len(s)) { store(element(s, usize(0)), usize(71)) } else { unit }
}

fn refresh(t: ref<write,Bin>, amount: usize) -> bool {
    match try_heap_array<usize>(amount) {
        None => { false },
        Some(fresh) => {
            let old = replace(t@data, fresh);
            let n = loan_read(old) { |w| len(array_span(w)) };
            assert(n == usize(3));
            let x = loan_read(old) { |w|
                let b = array_span(w);
                if (usize(0) < len(b)) { read(element(b, usize(0))) } else { usize(0) }
            };
            assert(x == usize(71));
            release_heap(old);
            true
        },
    }
}

fn relay(t: ref<write,Bin>, size: usize) -> bool { refresh(t, size) }
fn relay_two(t: ref<write,Bin>, size: usize) -> bool { relay(t, size) }

fn inspect(t: ref<read,Bin>, did: bool, size: usize) -> unit {
    let s = array_span(t@data);
    let n = len(s);
    let x = if (usize(0) < n) { read(element(s, usize(0))) } else { usize(0) };
    if (did) { assert(n == size); assert(x == usize(0)); }
    else { assert(n == usize(3)); assert(x == usize(71)); };
    let marker = read(t@mark);
    assert(marker == usize(29));
}

struct Pair { left: Bin, right: Bin }
fn bounded(p: ref<write,Pair>) -> unit {
    let other = p@right;
    let spare = array_span(other@data);
    let tag = read(other@mark);
    let changed = relay_two(p@left, usize(1));
    let n = len(spare);
    if (usize(0) < n) {
        let x = read(element(spare, usize(0)));
        assert(x == usize(0));
    } else { unit };
    assert(n == usize(2));
    assert(tag == usize(73));
    inspect(p@left, changed, usize(1))
}
fn main() -> unit {
    match try_heap_array<usize>(usize(3)) {
        None => { unit },
        Some(a) => {
            match try_heap_array<usize>(usize(2)) {
                None => { release_heap(a) },
                Some(b) => {
                    let p = Pair {
                        left: Bin { data: a, mark: usize(29) },
                        right: Bin { data: b, mark: usize(73) }
                    };
                    loan_write(p) { |v| seed(v@left); bounded(v) };
                    let Pair { left, right } = p;
                    let Bin { data: x, mark: mx } = left;
                    let Bin { data: y, mark: my } = right;
                    release_heap(x);
                    release_heap(y)
                },
            }
        },
    }
}
