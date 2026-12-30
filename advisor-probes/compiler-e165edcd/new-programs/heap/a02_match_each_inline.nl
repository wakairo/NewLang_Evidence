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

fn f(a: Cabinet, b: Cabinet) -> u8 { let x = match a { Vacant => { u8(0) }, Sealed(p) => { close_letter(Cabinet::Sealed(p)) }, }; let y = match b { Vacant => { u8(0) }, Sealed(q) => { close_letter(Cabinet::Sealed(q)) }, }; if (x < y) { y } else { x } }
fn main() -> unit { let a = open_letter(u8(5)); let b = open_letter(u8(6)); let n = f(a, b); assert(n <= u8(6)) }
