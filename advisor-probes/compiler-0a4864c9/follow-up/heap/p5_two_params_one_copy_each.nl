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

fn close_tagged(a: Cabinet, t: u8, u: u8) -> u8 { let x = close_letter(a); if (t < u) { t } else { u } }
fn main() -> unit { let a = open_letter(u8(5)); let n = close_tagged(a, u8(5), u8(6)); assert(n == u8(5) || n == u8(0)) }
