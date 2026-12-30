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

fn either(a: Cabinet, b: Cabinet) -> Cabinet {
    match a { Vacant => { b }, Sealed(claim) => { let n = close_letter(b); Cabinet::Sealed(claim) }, }
}
fn main() -> unit {
    let a = open_letter(u8(5)); let b = open_letter(u8(5)); let c = either(a, b); let n = close_letter(c); assert(n == u8(5) || n == u8(0))
}
