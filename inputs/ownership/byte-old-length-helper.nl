sum Delivery { Empty, Carry(HeapArray<byte>), }
fn route(old: HeapArray<byte>) -> Delivery {
    match try_heap_array<byte>(usize(1)) {
        None => { release_heap(old); Delivery::Empty },
        Some(fresh) => { release_heap(old); Delivery::Carry(fresh) },
    }
}
fn relay1(a: HeapArray<byte>) -> Delivery { route(a) }
fn relay2(a: HeapArray<byte>) -> Delivery { relay1(a) }
fn check_route() -> unit {
    match try_heap_array<byte>(usize(5)) {
        None => { unit },
        Some(old) => {
            let previous = loan_read(old) { |r| len(array_span(r)) };
            match relay2(old) {
                Empty => { unit },
                Carry(current) => {
                    let actual = loan_read(current) { |r| len(array_span(r)) };
                    assert(actual == usize(1));
                    let result = loan_read(current) { |r|
                        let s = array_span(r);
                        if (usize(3) < previous) { u8(read(element(s, usize(3)))) } else { u8(59) }
                    };
                    assert(result == u8(59));
                    release_heap(current)
                },
            }
        },
    }
}

fn main() -> unit { check_route() }
