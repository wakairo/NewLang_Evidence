struct Letter { seal: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain }
sum Cabinet { Vacant, Denied(u8), Sealed(Claim), }

fn close_letter(displaced: Cabinet) -> u8 {
    match displaced {
        Vacant => { u8(0) },
        Denied(code) => { code },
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

fn open_denied(v: u8) -> Cabinet {
    match try_allocate_one<Letter>() {
        None => { Cabinet::Denied(u8(1)) },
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
    match try_heap_array<u8>(usize(2)) {
        None => { false },
        Some(owner) => { release_heap(owner); true },
    }
}

fn f(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { if (p && probe()) { let x = close_letter(b); a } else { let x = close_letter(a); b } }
fn main() -> unit { let a = open_letter(u8(5)); let b = open_denied(u8(6)); let k = f(b, a, true); let n = close_letter(k); assert(n == u8(1)) }
