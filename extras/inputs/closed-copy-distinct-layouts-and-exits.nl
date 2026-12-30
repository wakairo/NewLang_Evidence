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

struct Wide { seal: u8, stamp: u8 }
struct Bundle { root: ptr<Wide>, room: Allocation, rule: LifetimeDomain }
sum Crate { Sealed(Bundle), Vacant, }

fn close_wide(displaced: Crate) -> u8 {
    match displaced {
        Vacant => { u8(0) },
        Sealed(claim) => {
            let Bundle { root, room, rule } = claim;
            let wide = loan_read(rule) { |stable|
                let actual = ref_from_ptr(read, root, stable);
                read(actual)
            };
            let open = loan_exclusive_read(rule) { |ending| destroy(root, ending) };
            let all = erase_slot<Wide>(open);
            finalize_domain(rule);
            deallocate(room, all);
            wide@seal
        },
    }
}

fn open_wide(v: u8) -> Crate {
    match try_allocate_one<Wide>() {
        None => { Crate::Vacant },
        Some(grant) => {
            let OneBacking { allocation: room, raw } = grant;
            let place = into_slot<Wide>(raw);
            let rule = lifetime_domain();
            let root = loan_read(rule) { |stable| initialize(place, Wide { seal: v, stamp: u8(201) }, stable) };
            Crate::Sealed(Bundle { root: root, room: room, rule: rule })
        },
    }
}

fn runtime_flag() -> bool {
    match try_allocate_one<u8>() {
        None => { false },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            deallocate(allocation, raw);
            true
        },
    }
}

struct Closed { first: u8, second: u8 }
fn dispose(mode: bool, a: Cabinet, cookie: u8, b: Crate) -> Closed {
    assert(cookie == u8(211));
    if (mode) {
        let second = close_wide(b);
        let first = close_letter(a);
        assert(first == u8(17) || first == u8(0));
        assert(second == u8(93) || second == u8(0));
        return Closed { first: second, second: first };
    } else { unit };
    let first = close_letter(a);
    let second = close_wide(b);
    assert(first == u8(17) || first == u8(0));
    assert(second == u8(93) || second == u8(0));
    Closed { first: first, second: second }
}
fn main() -> unit {
    let mode = runtime_flag();
    let left = open_letter(u8(17));
    let right = open_wide(u8(93));
    let result = dispose(mode, left, u8(211), right);
    let first = result@first;
    let second = result@second;
    if (mode) {
        assert(first == u8(93) || first == u8(0));
        assert(second == u8(17) || second == u8(0));
    } else {
        assert(first == u8(17) || first == u8(0));
        assert(second == u8(93) || second == u8(0));
    }
}
