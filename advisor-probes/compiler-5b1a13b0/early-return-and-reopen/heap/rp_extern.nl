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
unchecked extern(c) fn host(i: u64) -> u64;
export(c) fn entry() -> unit { let v = host(u64(0)); let a = open_letter(u8(5)); let k = if (v == u64(2)) { let x = close_letter(a); open_letter(u8(6)) } else { a }; let n = close_letter(k); host(u64(n)); }
