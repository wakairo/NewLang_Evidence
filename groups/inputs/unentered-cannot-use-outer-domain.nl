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

fn main() -> unit {
    match open_letter(u8(73)) {
        Vacant => { unit },
        Sealed(outer) => {
            let Claim { root: original_root, room: original_room, rule: original_domain } = outer;
            let state = u8(3);
            let fixed = Cabinet::Vacant;
            match fixed {
                Vacant => { unit },
                Sealed(hypothetical) => {
                    let Claim { root: wrong_root, room: ghost_room, rule: ghost_domain } = hypothetical;
                    let bad = loan_read(original_domain) { |permission| read(ref_from_ptr(read, wrong_root, permission)) };
                    let owned = Claim { root: wrong_root, room: ghost_room, rule: ghost_domain };
                    let seen = close_letter(Cabinet::Sealed(owned));
                    let prev = loan_write(state) { |w| replace(w, u8(0)) };
                    unit
                },
            };
            let original = Claim { root: original_root, room: original_room, rule: original_domain };
            let ended = close_letter(Cabinet::Sealed(original));
            assert(ended == u8(73));
            let result = u8(21) / state;
            assert(result == u8(7))
        },
    }
}
