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

fn route(full: bool, c: Cabinet, cookie: u8) -> Cabinet {
    assert(cookie == u8(219));
    loop (i = u8(0)) {
        if (i == u8(0)) { continue(i + u8(1)); }
        else {
            if (full) { let ended = close_letter(c); return open_letter(u8(61)); } else { break unit; };
        };
    };
    let n = close_letter(c);
    Cabinet::Vacant
}
fn main() -> unit {
    let full = probe();
    let c = open_letter(u8(53));
    let empty = route(full, Cabinet::Vacant, u8(219));
    assert(close_letter(empty) == u8(0));
    let d = route(full, c, u8(219));
    let after = open_letter(u8(71));
    let n = close_letter(after);
    let v = close_letter(d);
    assert(n == u8(71) || n == u8(0));
    assert(if (full) { v == u8(53) || v == u8(0) } else { v == u8(0) });
}
