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

fn step(c: Cabinet, open: bool) -> Cabinet {
    match c {
        Vacant => { if (open) { open_letter(u8(5)) } else { Cabinet::Vacant } },
        Sealed(claim) => { if (open) { Cabinet::Sealed(claim) } else { let n = close_letter(Cabinet::Sealed(claim)); Cabinet::Vacant } },
    }
}
fn main() -> unit {
    let last = loop (c = Cabinet::Vacant, i = u8(0)) {
        if (i < u8(4)) { continue(step(c, i < u8(2)), i + u8(1)); } else { break c; };
    };
    let n = close_letter(last); assert(n == u8(5) || n == u8(0))
}
