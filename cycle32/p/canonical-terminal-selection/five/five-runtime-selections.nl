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


export(c) fn select_five(i0: u8, i1: u8, i2: u8, i3: u8, i4: u8) -> u8 {
    let a0 = open_letter(u8(5));
    let b0 = open_letter(u8(6));
    let k0 = if (i0 < u8(3)) { let closed = close_letter(b0); a0 } else { let closed = close_letter(a0); b0 };
    let r0 = close_letter(k0);
    assert(r0 <= u8(6));
    let a1 = open_letter(u8(5));
    let b1 = open_letter(u8(6));
    let k1 = if (i1 < u8(3)) { let closed = close_letter(b1); a1 } else { let closed = close_letter(a1); b1 };
    let r1 = close_letter(k1);
    assert(r1 <= u8(6));
    let a2 = open_letter(u8(5));
    let b2 = open_letter(u8(6));
    let k2 = if (i2 < u8(3)) { let closed = close_letter(b2); a2 } else { let closed = close_letter(a2); b2 };
    let r2 = close_letter(k2);
    assert(r2 <= u8(6));
    let a3 = open_letter(u8(5));
    let b3 = open_letter(u8(6));
    let k3 = if (i3 < u8(3)) { let closed = close_letter(b3); a3 } else { let closed = close_letter(a3); b3 };
    let r3 = close_letter(k3);
    assert(r3 <= u8(6));
    let a4 = open_letter(u8(5));
    let b4 = open_letter(u8(6));
    let k4 = if (i4 < u8(3)) { let closed = close_letter(b4); a4 } else { let closed = close_letter(a4); b4 };
    let r4 = close_letter(k4);
    assert(r4 <= u8(6));
    r4
}
