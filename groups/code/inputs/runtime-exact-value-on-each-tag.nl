struct Letter { seal: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain }
sum Cabinet { Failed(u8), Sealed(Claim), }

fn close_letter(displaced: Cabinet) -> u8 {
    match displaced {
        Failed(why) => { why },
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

fn open_letter(v: u8, reason: u8) -> Cabinet {
    match try_allocate_one<Letter>() {
        None => { Cabinet::Failed(reason) },
        Some(grant) => {
            let OneBacking { allocation: room, raw } = grant;
            let place = into_slot<Letter>(raw);
            let rule = lifetime_domain();
            let root = loan_read(rule) { |stable| initialize(place, Letter { seal: v }, stable) };
            Cabinet::Sealed(Claim { root: root, room: room, rule: rule })
        },
    }
}

fn available() -> bool {
    match try_allocate_one<u8>() {
        None => { false },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            deallocate(allocation, raw);
            true
        },
    }
}

fn main() -> unit {
    let flag = available();
    let why = if (flag) { u8(217) } else { u8(93) };
    let c = open_letter(u8(41), why);
    let first = match c {
        Failed(actual) => { assert(actual == why); u8(0) },
        Sealed(carried) => {
            let actual = close_letter(Cabinet::Sealed(carried));
            assert(actual == u8(41));
            u8(1)
        },
    };
    let d = open_letter(u8(61), u8(143));
    let second = match d {
        Failed(actual) => { assert(actual == u8(143)); u8(0) },
        Sealed(carried) => {
            let actual = close_letter(Cabinet::Sealed(carried));
            assert(actual == u8(61));
            u8(1)
        },
    };
    assert(first <= u8(1) && second <= u8(1));
}
