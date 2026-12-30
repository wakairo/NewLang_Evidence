struct Claim { data: HeapArray<u8>, seal: u8 }
sum Cabinet { Vacant, Sealed(Claim), }

fn close_letter(displaced: Cabinet) -> u8 {
    match displaced {
        Vacant => { u8(0) },
        Sealed(claim) => {
            let Claim { data, seal } = claim;
            release_heap(data);
            seal
        },
    }
}

fn open_letter(v: u8) -> Cabinet {
    match try_heap_array<u8>(usize(4)) {
        None => { Cabinet::Vacant },
        Some(raw) => {
            Cabinet::Sealed(Claim { data: raw, seal: v })
        },
    }
}

fn main() -> unit {
    let done = loop (i = u8(0)) {
        if (i < u8(3)) {
            match open_letter(i) {
                Vacant => { break i; },
                Sealed(claim) => { let v = close_letter(Cabinet::Sealed(claim)); continue(i + u8(1)); },
            }
        } else { break i; };
    };
    assert(done <= u8(3))
}
