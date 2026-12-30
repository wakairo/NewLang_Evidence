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

sum Other { Empty, Full(Claim), }
fn convert(c: Cabinet) -> Other { match c { Vacant => { Other::Empty }, Sealed(claim) => { Other::Full(claim) }, } }
fn main() -> unit { match convert(open_letter(u8(5))) { Empty => { unit }, Full(claim) => { let n = close_letter(Cabinet::Sealed(claim)); assert(n == u8(5) || n == u8(0)) }, } }
