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

sum Got { Bad(u8), None2, Good(Claim), }
fn f(v: u8) -> Got { if (v == u8(0)) { return Got::Bad(u8(3)); } else { unit }; match open_letter(v) { Vacant => { Got::None2 }, Sealed(p) => { Got::Good(p) }, } }
fn main() -> unit { match f(u8(4)) { Bad(r) => { unit }, None2 => { unit }, Good(p) => { let n = close_letter(Cabinet::Sealed(p)); assert(n == u8(4)) }, } }
