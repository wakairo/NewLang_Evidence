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

struct Pair { l: Claim, r: Claim }
sum Both { Nope, Yes(Pair), }
fn f(a: Cabinet, b: Cabinet) -> Both { match a { Vacant => { let x = close_letter(b); Both::Nope }, Sealed(p) => { match b { Vacant => { let x = close_letter(Cabinet::Sealed(p)); Both::Nope }, Sealed(q) => { Both::Yes(Pair { l: p, r: q }) }, } }, } }
fn main() -> unit { let a = open_letter(u8(5)); let b = open_letter(u8(6)); match f(a, b) { Nope => { unit }, Yes(k) => { let Pair { l, r } = k; let n = close_letter(Cabinet::Sealed(l)); let m = close_letter(Cabinet::Sealed(r)); assert(n == u8(5) && m == u8(6)) }, } }
