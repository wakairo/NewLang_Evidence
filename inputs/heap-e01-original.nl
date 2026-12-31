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

fn f() -> Cabinet { loop (i = u8(0)) { if (i < u8(3)) { match open_letter(i) { Vacant => { continue(i + u8(1)); }, Sealed(p) => { return Cabinet::Sealed(p); }, } } else { break Cabinet::Vacant; } } }
fn main() -> unit { let c = f(); let n = close_letter(c); assert(n <= u8(2)) }
