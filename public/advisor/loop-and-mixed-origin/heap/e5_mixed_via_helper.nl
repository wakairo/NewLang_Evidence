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

fn ch(a: Cabinet, b: Cabinet, i: u8) -> Cabinet { if (i < u8(3)) { let x = close_letter(b); a } else { let y = close_letter(a); b } }
fn g(a: Cabinet, i: u8) -> Cabinet { ch(a, open_letter(u8(6)), i) }
fn f(i: u8) -> u8 { let r = g(open_letter(u8(5)), i); close_letter(r) }
fn main() -> unit { let n = f(u8(1)); let m = f(u8(7)); assert(n <= u8(9)); assert(m <= u8(9)) }
