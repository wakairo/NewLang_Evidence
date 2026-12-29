sum Delivery { Accepted, Retry(HeapArray<byte>), }

fn deliver(a: HeapArray<byte>, ready: bool) -> Delivery {
    if (ready) { release_heap(a); Delivery::Accepted }
    else { Delivery::Retry(a) }
}
fn relay(d: Delivery) -> Delivery { d }

fn observe(d: Delivery, expected_len: usize) -> unit {
    match d {
        Accepted => { unit },
        Retry(a) => {
            let observed = loan_read(a) { |r| len(array_span(r)) };
            assert(observed == expected_len);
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
                    observe(relay(relay(deliver(right, false))), second_len);
                    release_heap(right);
                    let left_len = loan_read(left) { |r| len(array_span(r)) };
                    assert(left_len == usize(3));
                    observe(relay(relay(deliver(left, true))), usize(3));
                },
            }
        },
    }
}
fn main() -> unit {
    exercise(usize(3));
    exercise(usize(5))
}
