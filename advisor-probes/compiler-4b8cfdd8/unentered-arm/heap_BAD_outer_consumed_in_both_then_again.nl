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

fn main() -> unit { let b = open_letter(u8(3)); let c = Cabinet::Vacant;
match c { Vacant => { let m = close_letter(b); unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); let m = close_letter(b); unit }, }; let k = close_letter(b); unit }
