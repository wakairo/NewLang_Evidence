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

fn g(i: u8) -> Cabinet { loop (j = u8(0)) { if (j < u8(3)) { match open_letter(j) { Vacant => { continue(j + u8(1)); }, Sealed(p) => { if (j == i) { return Cabinet::Sealed(p); } else { let x = close_letter(Cabinet::Sealed(p)); continue(j + u8(1)); } }, } } else { break Cabinet::Vacant; } } }
fn f(i: u8) -> u8 { close_letter(g(i)) }
fn main() -> unit { let n = f(u8(1)); let m = f(u8(7)); assert(n <= u8(9)); assert(m <= u8(9)) }
