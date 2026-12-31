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

fn ch(a: Cabinet, b: Cabinet, i: u8) -> Cabinet { if (i < u8(3)) { let x = close_letter(b); a } else { let y = close_letter(a); b } }
fn g(a: Cabinet, i: u8) -> Cabinet { ch(a, open_letter(u8(6)), i) }
fn f(i: u8) -> u8 { let r = g(open_letter(u8(5)), i); close_letter(r) }
fn main() -> unit { let n = f(u8(1)); let m = f(u8(7)); assert(n <= u8(9)); assert(m <= u8(9)) }
