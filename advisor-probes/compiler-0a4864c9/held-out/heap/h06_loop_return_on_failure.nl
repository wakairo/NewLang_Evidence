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

fn fill(n: u8) -> bool {
    let z = loop (i = u8(0)) {
        if (i < n) {
            match open_letter(i) {
                Vacant => { return false; },
                Sealed(claim) => { let v = close_letter(Cabinet::Sealed(claim)); continue(i + u8(1)); },
            }
        } else { break u8(0); }
    };
    true
}
fn main() -> unit { let r = fill(u8(3)); unit }
