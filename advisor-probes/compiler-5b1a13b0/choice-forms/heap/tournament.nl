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
fn choose(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { if (p) { let x = close_letter(b); a } else { let y = close_letter(a); b } }
fn main() -> unit { let v = match open_letter(u8(2)) { Vacant => { u8(0) }, Sealed(p) => { let z = close_letter(Cabinet::Sealed(p)); u8(2) }, }; let a = open_letter(u8(5)); let b = open_letter(u8(6)); let c = open_letter(u8(7)); let d = open_letter(u8(8)); let k = choose(choose(a, b, v == u8(2)), choose(c, d, v == u8(1)), v == u8(0)); let n = close_letter(k); assert(n <= u8(9)) }
