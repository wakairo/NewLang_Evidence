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


fn probe(c: Cabinet) -> usize { match pass(c) { Vacant => { usize(2) }, Sealed(q) => { let z = close_letter(Cabinet::Sealed(q)); usize(1) }, } }
fn main() -> unit { let i = probe(Cabinet::Vacant); match try_heap_array<u8>(usize(4)) { None => { unit }, Some(h) => { let x = loan_read(h) { |r| let s = array_span(r); read(element(s, i)) }; release_heap(h); unit }, } }
