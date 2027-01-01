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
fn go(i: u8, v: u8, best: Cabinet) -> Cabinet { if (i < u8(3)) { let b = open_letter(i); let w = if (i == v) { let x = close_letter(best); b } else { let y = close_letter(b); best }; go(i + u8(1), v, w) } else { best } }
fn main() -> unit { let v = match open_letter(u8(2)) { Vacant => { u8(0) }, Sealed(p) => { let z = close_letter(Cabinet::Sealed(p)); u8(2) }, }; let a = open_letter(u8(5)); let k = go(u8(0), v, a); let n = close_letter(k); assert(n <= u8(9)) }
