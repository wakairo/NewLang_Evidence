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

sum Kept { Lost, Held(Claim), }
fn f(a: Cabinet, keep: bool) -> Kept { match a { Vacant => { Kept::Lost }, Sealed(p) => { if (keep) { Kept::Held(p) } else { let x = close_letter(Cabinet::Sealed(p)); Kept::Lost } }, } }
fn main() -> unit {
    let mark = match f(open_letter(u8(5)), false) {
        Lost => { usize(3) },
        Held(p) => { let n = close_letter(Cabinet::Sealed(p)); assert(n == u8(5)); usize(5) },
    };
    match try_heap_array<u8>(mark) {
        None => { unit },
        Some(marker) => { release_heap(marker) },
    }
}
