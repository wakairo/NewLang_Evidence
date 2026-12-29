sum Delivery { Accepted, Retry(HeapArray<byte>), }

fn deliver(a: HeapArray<byte>, ready: bool) -> Delivery {
    if (ready) { release_heap(a); Delivery::Accepted }
    else { Delivery::Retry(a) }
}
fn relay(d: Delivery) -> Delivery { d }

fn observe(d: Delivery, expected_len: usize, pattern: u8) -> unit {
    match d {
        Accepted => { unit },
        Retry(a) => {
            let observed = loan_read(a) { |r| len(array_span(r)) };
            assert(observed == expected_len);
            let marker = loan_read(a) { |r|
                let s = array_span(r);
                if (usize(0) < len(s)) { u8(read(element(s, usize(0)))) } else { u8(0) }
            };
            assert(marker == pattern);
            release_heap(a)
        },
    }
}

fn exercise(second_len: usize) -> unit {
    match try_heap_array<byte>(usize(3)) {
        None => { unit },
        Some(left) => {
            match try_heap_array<byte>(second_len) {
                None => { release_heap(left) },
                Some(right) => {
                    loan_write(left) { |w| store(element(array_span(w), usize(0)), byte(u8(41))); };
                    loan_write(right) { |w|
                        let s = array_span(w);
                        if (usize(0) < len(s)) { store(element(s, usize(0)), byte(u8(67))) } else { unit }
                    };
                    observe(relay(relay(deliver(right, false))), second_len, u8(67));
                    let left_marker = loan_read(left) { |r| u8(read(element(array_span(r), usize(0)))) };
                    assert(left_marker == u8(41));
                    let left_len = loan_read(left) { |r| len(array_span(r)) };
                    assert(left_len == usize(3));
                    observe(relay(relay(deliver(left, true))), usize(3), u8(41));
                },
            }
        },
    }
}
fn main() -> unit {
    exercise(usize(3));
    exercise(usize(5))
}
