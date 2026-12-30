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

struct Both { first: Claim, second: Claim }
sum Pair { Neither, Ready(Both), }
fn open_both(v: u8) -> Pair {
    match open_letter(v) {
        Vacant => { Pair::Neither },
        Sealed(a) => {
            match open_letter(v) {
                Vacant => { let n = close_letter(Cabinet::Sealed(a)); Pair::Neither },
                Sealed(b) => { Pair::Ready(Both { first: a, second: b }) },
            }
        },
    }
}
fn main() -> unit {
    match open_both(u8(5)) {
        Neither => { unit },
        Ready(both) => { let Both { first, second } = both; let x = close_letter(Cabinet::Sealed(first)); let y = close_letter(Cabinet::Sealed(second)); unit },
    }
}
