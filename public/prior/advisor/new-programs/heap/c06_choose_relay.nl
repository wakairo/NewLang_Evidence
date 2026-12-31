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

fn g(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { if (p) { let x = close_letter(b); a } else { let x = close_letter(a); b } }
fn f(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { g(b, a, p) }
fn main() -> unit { let a = open_letter(u8(5)); let b = open_letter(u8(6)); let k = f(a, b, true); let n = close_letter(k); assert(n == u8(6) || n == u8(0)) }
