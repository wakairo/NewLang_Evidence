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

struct Desk { left: Cabinet, right: Cabinet }
fn open_desk(v: u8) -> Desk { let l = open_letter(v); let r = open_letter(v); Desk { left: l, right: r } }
fn close_desk(desk: Desk) -> unit { let Desk { left, right } = desk; let x = close_letter(left); let y = close_letter(right); unit }
fn main() -> unit { let d = open_desk(u8(4)); close_desk(d) }
