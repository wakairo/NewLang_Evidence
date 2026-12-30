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

sum Shelf { Bare, Full(Claim), }
fn f(a: Cabinet, s: Shelf) -> u8 { let x = close_letter(a); match s { Bare => { x }, Full(p) => { close_letter(Cabinet::Sealed(p)) }, } }
fn main() -> unit { let a = open_letter(u8(5)); let n = f(a, Shelf::Bare); assert(n <= u8(5)) }
