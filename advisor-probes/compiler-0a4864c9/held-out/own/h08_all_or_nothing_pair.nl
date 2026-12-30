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

struct Both { first: Claim, second: Claim }
sum Pair { Neither, Ready(Both), }
fn open_both(v: u8) -> Pair {
    match open_letter(v) {
        Vacant => { Pair::Neither },
        Sealed(a) => {
            match open_letter(v) {
                Vacant => { let n = close_letter(Cabinet::Sealed(a)); Pair::Neither },
                Sealed(b) => { Pair::Ready(Both { first: a, second: b }) },
            }
        },
    }
}
fn main() -> unit {
    match open_both(u8(5)) {
        Neither => { unit },
        Ready(both) => { let Both { first, second } = both; let x = close_letter(Cabinet::Sealed(first)); let y = close_letter(Cabinet::Sealed(second)); unit },
    }
}
