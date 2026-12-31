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

fn probe() -> bool { match try_heap_array<u8>(usize(1)) { None => { false }, Some(h) => { release_heap(h); true }, } }
fn f() -> u8 { let p = probe(); let a = open_letter(u8(5)); let b = open_letter(u8(6)); let k = if (p) { let x = close_letter(b); a } else { let y = close_letter(a); b }; close_letter(k) }
fn main() -> unit { let n = f(); assert(n <= u8(9)) }
