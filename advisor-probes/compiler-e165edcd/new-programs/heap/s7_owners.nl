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

fn f(p0: Cabinet, p1: Cabinet, p2: Cabinet, p3: Cabinet, p4: Cabinet, p5: Cabinet, p6: Cabinet) -> u8 { let x0 = close_letter(p0); let x1 = close_letter(p1); let x2 = close_letter(p2); let x3 = close_letter(p3); let x4 = close_letter(p4); let x5 = close_letter(p5); let x6 = close_letter(p6); x0 }
fn main() -> unit { let c0 = open_letter(u8(1)); let c1 = open_letter(u8(2)); let c2 = open_letter(u8(3)); let c3 = open_letter(u8(4)); let c4 = open_letter(u8(5)); let c5 = open_letter(u8(6)); let c6 = open_letter(u8(7)); let n = f(c0, c1, c2, c3, c4, c5, c6); unit }
