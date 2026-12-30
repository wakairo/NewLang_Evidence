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

struct Reply { status: u8, body: Cabinet }
fn serve(v: u8) -> Reply {
    match open_letter(v) {
        Vacant => { Reply { status: u8(50), body: Cabinet::Vacant } },
        Sealed(claim) => { Reply { status: u8(20), body: Cabinet::Sealed(claim) } },
    }
}
fn main() -> unit { let Reply { status, body } = serve(u8(5)); let n = close_letter(body); assert(n == u8(5) || n == u8(0)) }
