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

fn open_raw(v: u8) -> Cabinet {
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

fn open_letter(v: u8) -> Cabinet { if (v == u8(0)) { Cabinet::Vacant } else { open_raw(v) } }
fn probe() -> bool {
    match try_allocate_one<u8>() {
        None => { false },
        Some(g) => {
            let OneBacking { allocation: token, raw: slot } = g;
            deallocate(token, slot);
            true
        },
    }
}

fn main() -> unit {
    match try_allocate_one<u8>() {
        None => { unit },
        Some(outside) => {
            let OneBacking { allocation: keep, raw: raw_a } = outside;
            let home = into_slot<u8>(raw_a);
            let term = lifetime_domain();
            let pointer = loan_read(term) { |gate| initialize(home, u8(229), gate) };
            let retained = loan_read(term) { |gate|
                let r = ref_from_ptr(read, pointer, gate);
                let before = read(r);
                assert(before == u8(229));
                let pre_trial = open_letter(u8(0));
                let pre = close_letter(pre_trial);
                assert(pre == u8(0));
                let after = open_letter(if (probe()) { u8(0) } else { u8(53) });
                let ended = close_letter(after);
                assert(ended == u8(0) || ended == u8(53));
                let final = open_letter(u8(71));
                let kept = close_letter(final);
                assert(kept == u8(71) || kept == u8(0));
                read(r)
            };
            assert(retained == u8(229));
            let vacant = loan_exclusive_read(term) { |gate| destroy(pointer, gate) };
            deallocate(keep, erase_slot<u8>(vacant));
            finalize_domain(term)
        },
    }
}
