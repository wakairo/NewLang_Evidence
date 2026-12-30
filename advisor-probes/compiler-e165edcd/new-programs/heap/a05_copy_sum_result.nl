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

sum Report { Empty, Had(u8), }
fn f(a: Cabinet, b: Cabinet) -> Report { let x = close_letter(a); let y = close_letter(b); if (x == u8(0)) { Report::Empty } else { Report::Had(y) } }
fn main() -> unit { let a = open_letter(u8(5)); let b = open_letter(u8(6)); match f(a, b) { Empty => { unit }, Had(v) => { assert(v <= u8(6)) }, } }
