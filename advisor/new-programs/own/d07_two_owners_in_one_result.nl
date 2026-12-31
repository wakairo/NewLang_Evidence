struct Letter { seal: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain }
sum Cabinet { Vacant, Sealed(Claim), }

fn close_letter(displaced: Cabinet) -> u8 {
    match displaced {
        Vacant => { u8(0) },
        Sealed(claim) => {
            let Claim { root, room, rule } = claim;
            let letter = loan_read(rule) { |stable|
                let actual = ref_from_ptr(read, root, stable);
                read(actual)
            };
            let open = loan_exclusive_read(rule) { |ending| destroy(root, ending) };
            let all = erase_slot<Letter>(open);
            finalize_domain(rule);
            deallocate(room, all);
            letter@seal
        },
    }
}

fn open_letter(v: u8) -> Cabinet {
    match try_allocate_one<Letter>() {
        None => { Cabinet::Vacant },
        Some(grant) => {
            let OneBacking { allocation: room, raw } = grant;
            let place = into_slot<Letter>(raw);
            let rule = lifetime_domain();
            let root = loan_read(rule) { |stable| initialize(place, Letter { seal: v }, stable) };
            Cabinet::Sealed(Claim { root: root, room: room, rule: rule })
        },
    }
}

struct Pair { l: Claim, r: Claim }
sum Both { Nope, Yes(Pair), }
fn f(a: Cabinet, b: Cabinet) -> Both { match a { Vacant => { let x = close_letter(b); Both::Nope }, Sealed(p) => { match b { Vacant => { let x = close_letter(Cabinet::Sealed(p)); Both::Nope }, Sealed(q) => { Both::Yes(Pair { l: p, r: q }) }, } }, } }
fn main() -> unit { let a = open_letter(u8(5)); let b = open_letter(u8(6)); match f(a, b) { Nope => { unit }, Yes(k) => { let Pair { l, r } = k; let n = close_letter(Cabinet::Sealed(l)); let m = close_letter(Cabinet::Sealed(r)); assert(n == u8(5) && m == u8(6)) }, } }
