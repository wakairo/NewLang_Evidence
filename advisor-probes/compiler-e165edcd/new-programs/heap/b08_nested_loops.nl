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

fn main() -> unit { let r = loop (i = u8(0)) { if (i < u8(2)) { let k = loop (j = u8(0)) { if (j < u8(2)) { match open_letter(j) { Vacant => { break j; }, Sealed(p) => { let v = close_letter(Cabinet::Sealed(p)); continue(j + u8(1)); }, } } else { break j; } }; continue(i + u8(1)); } else { break i; } }; assert(r == u8(2)) }
