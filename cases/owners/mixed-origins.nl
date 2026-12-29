struct Bin { content: HeapArray<u8>, stamp: u8 }
sum Shipment { Old(Bin), New(HeapArray<u8>), Missing, Plain(u8), }
fn route(owned: HeapArray<u8>, limited: bool, no_payload: bool) -> Shipment {
    if (no_payload) {
        release_heap(owned);
        return Shipment::Plain(u8(39));
    } else { unit };
    match try_heap_array<u8>(usize(2)) {
        None => { Shipment::Old(Bin { content: owned, stamp: u8(77) }) },
        Some(fresh) => {
            if (limited) { release_heap(owned); Shipment::New(fresh) }
            else { release_heap(fresh); Shipment::Old(Bin { content: owned, stamp: u8(91) }) }
        },
    }
}
fn through(a: HeapArray<u8>, limited: bool, no_payload: bool) -> Shipment { route(a, limited, no_payload) }
fn check_owner(limited: bool, no_payload: bool) -> unit {
    match try_heap_array<u8>(usize(6)) {
        None => { unit },
        Some(old) => {
            loan_write(old) { |w|
                let s = array_span(w);
                if (usize(0) < len(s)) { store(element(s, usize(0)), u8(53)) }
                else { unit }
            };
            let seen = through(old, limited, no_payload);
            match seen {
                Old(bin) => {
                    let Bin { content, stamp } = bin;
                    loan_read(content) { |q|
                        let s = array_span(q);
                        let n = len(s);
                        assert(n == usize(6));
                        if (usize(0) < n) { let v = read(element(s, usize(0))); assert(v == u8(53)); }
                        else { unit }
                    };
                    assert(!no_payload);
                    if (limited) { assert(stamp == u8(77)) } else { assert(stamp == u8(77) || stamp == u8(91)) };
                    release_heap(content)
                },
                New(content) => {
                    loan_read(content) { |q|
                        let s = array_span(q);
                        let n = len(s);
                        assert(n == usize(2));
                        if (usize(0) < n) { let v = read(element(s, usize(0))); assert(v == u8(0)); }
                        else { unit }
                    };
                    assert(limited && !no_payload);
                    release_heap(content)
                },
                Missing => { assert(false) },
                Plain(tag) => { assert(no_payload && tag == u8(39)) },
            }
        },
    }
}

fn main() -> unit { check_owner(false, false); check_owner(true, false); check_owner(true, true) }
