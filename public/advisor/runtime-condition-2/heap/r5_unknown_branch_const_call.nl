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

fn step(j: u8, i: u8) -> u8 { let a = open_letter(u8(5)); let b = open_letter(u8(6)); let k = if (j == i) { let x = close_letter(b); a } else { let y = close_letter(a); b }; close_letter(k) }
fn main() -> unit { let q = open_letter(u8(2)); let v = close_letter(q); let n = if (v == u8(2)) { step(u8(1), u8(1)) } else { step(u8(1), u8(2)) }; assert(n <= u8(9)) }
