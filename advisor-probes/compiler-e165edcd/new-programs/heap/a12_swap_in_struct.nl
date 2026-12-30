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

struct Desk { left: Cabinet, right: Cabinet }
fn f(d: Desk) -> u8 { let Desk { left, right } = d; let x = close_letter(left); let y = close_letter(right); y }
fn main() -> unit { let a = open_letter(u8(5)); let b = open_letter(u8(6)); let n = f(Desk { left: a, right: b }); assert(n == u8(6) || n == u8(0)) }
