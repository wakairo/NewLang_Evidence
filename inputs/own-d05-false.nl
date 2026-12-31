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

sum Kept { Lost, Held(Claim), }
fn f(a: Cabinet, keep: bool) -> Kept { match a { Vacant => { Kept::Lost }, Sealed(p) => { if (keep) { Kept::Held(p) } else { let x = close_letter(Cabinet::Sealed(p)); Kept::Lost } }, } }
fn main() -> unit {
    let mark = match f(open_letter(u8(5)), false) {
        Lost => { usize(3) },
        Held(p) => { let n = close_letter(Cabinet::Sealed(p)); assert(n == u8(5)); usize(5) },
    };
    match try_heap_array<u8>(mark) {
        None => { unit },
        Some(marker) => { release_heap(marker) },
    }
}
