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

fn f() -> u8 {  let r = loop (i = u8(0)) { if (i < u8(3)) { match open_letter(i) { Vacant => { return u8(9); }, Sealed(p) => { match open_letter(i) { Vacant => { let v = close_letter(Cabinet::Sealed(p)); return u8(8); }, Sealed(q) => { let v = close_letter(Cabinet::Sealed(p)); let w = close_letter(Cabinet::Sealed(q)); continue(i + u8(1)); }, } }, } } else { break i; } }; r }
fn main() -> unit { let r = f(); unit }
