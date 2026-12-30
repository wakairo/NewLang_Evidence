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

fn f(n: u8) -> bool { let o = open_letter(u8(9)); let r = loop (i = u8(0)) { if (i < n) { match open_letter(i) { Vacant => { let k = close_letter(o); return false; }, Sealed(p) => { let v = close_letter(Cabinet::Sealed(p)); continue(i + u8(1)); }, } } else { break i; } }; let k = close_letter(o); true }
fn main() -> unit { let b = f(u8(3)); unit }
