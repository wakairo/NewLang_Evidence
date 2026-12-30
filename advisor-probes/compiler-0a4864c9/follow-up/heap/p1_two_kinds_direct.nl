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

sum Outcome { NoRoom, Rejected(u8), Opened(Claim), }
fn request(v: u8) -> Outcome {
    match open_letter(v) { Vacant => { Outcome::NoRoom }, Sealed(claim) => { Outcome::Opened(claim) }, }
}
fn main() -> unit { match request(u8(5)) { NoRoom => { unit }, Rejected(why) => { unit }, Opened(claim) => { let n = close_letter(Cabinet::Sealed(claim)); assert(n == u8(5) || n == u8(0)) }, } }
