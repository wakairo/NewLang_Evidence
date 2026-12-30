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
fn f(a: Cabinet) -> Kept { match a { Vacant => { Kept::Lost }, Sealed(p) => { Kept::Held(p) }, } }
fn g(k: Kept) -> Cabinet { match k { Lost => { Cabinet::Vacant }, Held(p) => { Cabinet::Sealed(p) }, } }
fn main() -> unit { let c = g(f(open_letter(u8(5)))); let n = close_letter(c); assert(n == u8(5) || n == u8(0)) }
