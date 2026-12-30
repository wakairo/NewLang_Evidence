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

fn total(n: u8) -> u8 { loop (i = u8(0), t = u8(0)) { if (i < n) { match open_letter(i) { Vacant => { return u8(255); }, Sealed(p) => { let v = close_letter(Cabinet::Sealed(p)); if (t < u8(100)) { continue(i + u8(1), t + u8(1)); } else { break t; } }, } } else { break t; } } }
fn main() -> unit { let n = total(u8(3)); assert(n == u8(3) || n == u8(255)) }
