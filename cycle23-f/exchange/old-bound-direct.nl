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

    fn main() -> unit {
        match try_heap_array<usize>(usize(3)) {
            None => { unit },
            Some(initial) => {
                let b = Bin { data: initial, mark: usize(29) };
                loan_write(b) { |t| seed(t);
        let was = len(array_span(t@data));
        if (usize(2) < was) {
            let did = refresh(t, usize(1));
            if (did) { let x = read(element(array_span(t@data), usize(2))); }
            else { unit };
        } else { unit };

unit };
                let Bin { data, mark } = b;
                release_heap(data)
            },
        }
    }
