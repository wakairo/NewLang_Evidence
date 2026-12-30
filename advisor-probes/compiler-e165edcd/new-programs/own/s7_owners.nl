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

fn f(p0: Cabinet, p1: Cabinet, p2: Cabinet, p3: Cabinet, p4: Cabinet, p5: Cabinet, p6: Cabinet) -> u8 { let x0 = close_letter(p0); let x1 = close_letter(p1); let x2 = close_letter(p2); let x3 = close_letter(p3); let x4 = close_letter(p4); let x5 = close_letter(p5); let x6 = close_letter(p6); x0 }
fn main() -> unit { let c0 = open_letter(u8(1)); let c1 = open_letter(u8(2)); let c2 = open_letter(u8(3)); let c3 = open_letter(u8(4)); let c4 = open_letter(u8(5)); let c5 = open_letter(u8(6)); let c6 = open_letter(u8(7)); let n = f(c0, c1, c2, c3, c4, c5, c6); unit }
