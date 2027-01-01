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

fn other(x: u8) -> u8 { x }
fn pass(c: Cabinet) -> Cabinet { c }
struct Box { c: Cabinet, n: u8 }
fn main() -> unit { let v = match open_letter(u8(2)) { Vacant => { u8(0) }, Sealed(p) => { let z = close_letter(Cabinet::Sealed(p)); u8(2) }, }; let a = open_letter(u8(5)); let b = open_letter(u8(6)); let q = if (v == u8(2)) { let x = close_letter(b); Box { c: a, n: u8(1) } } else { let y = close_letter(a); Box { c: b, n: u8(2) } }; let Box { c, n: nn } = q; let k = c; let n = close_letter(k); assert(n <= u8(9)) }
