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

struct Desk { left: Cabinet, right: Cabinet }
fn f(d: Desk) -> u8 { let Desk { left, right } = d; let x = close_letter(left); let y = close_letter(right); y }
fn main() -> unit { let a = open_letter(u8(5)); let b = open_letter(u8(6)); let n = f(Desk { left: a, right: b }); assert(n == u8(6) || n == u8(0)) }
