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

fn close_two(left: Cabinet, cookie: u8, right: Cabinet, request_left: bool) -> u8 {
    assert(cookie == u8(211));
    let x = close_letter(left);
    let y = close_letter(right); let again = close_letter(right);
    assert(x == u8(17) || x == u8(0));
    assert(y == u8(93) || y == u8(0));
    if (request_left) { return x; } else { unit };
    y
}
fn main() -> unit {
    let left = open_letter(u8(17));
    let right = open_letter(u8(93));
    let got = close_two(left, u8(211), right, true);
    assert(got == u8(17) || got == u8(0));
    let zero = close_two(Cabinet::Vacant, u8(211), Cabinet::Vacant, false);
    assert(zero == u8(0))
}
