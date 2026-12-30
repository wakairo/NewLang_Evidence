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

fn main() -> unit { let r = loop (i = u8(0)) { if (i < u8(2)) { match open_letter(i) { Vacant => { break i; }, Sealed(p) => { match open_letter(i) { Vacant => { let v = close_letter(Cabinet::Sealed(p)); break i; }, Sealed(q) => { match open_letter(i) { Vacant => { let v = close_letter(Cabinet::Sealed(p)); let w = close_letter(Cabinet::Sealed(q)); break i; }, Sealed(s) => { let v = close_letter(Cabinet::Sealed(p)); let w = close_letter(Cabinet::Sealed(q)); let u = close_letter(Cabinet::Sealed(s)); continue(i + u8(1)); }, } }, } }, } } else { break i; } }; assert(r <= u8(2)) }
