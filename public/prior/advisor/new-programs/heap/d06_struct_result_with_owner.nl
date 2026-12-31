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

struct Pack { box2: Claim, tag: u8 }
sum Sent { Nope, Yes(Pack), }
fn f(a: Cabinet) -> Sent { match a { Vacant => { Sent::Nope }, Sealed(p) => { Sent::Yes(Pack { box2: p, tag: u8(9) }) }, } }
fn main() -> unit { match f(open_letter(u8(5))) { Nope => { unit }, Yes(k) => { let Pack { box2, tag } = k; let n = close_letter(Cabinet::Sealed(box2)); assert(n == u8(5)) }, } }
