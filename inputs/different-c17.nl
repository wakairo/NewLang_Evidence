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
    match try_heap_array<u8>(usize(2)) {
        None => { false },
        Some(scratch) => { release_heap(scratch); true },
    }
}

fn choose(first: Cabinet, second: Cabinet, pick_first: bool) -> Cabinet {
    if (pick_first && probe()) {
        let unused = close_letter(second);
        first
    } else {
        let unused = close_letter(first);
        second
    }
}

fn main() -> unit {
    let first = open_letter(u8(5));
    let second = open_letter(u8(6));
    match second {
        Vacant => { let n = close_letter(first); assert(n <= u8(5)) },
        Sealed(claim) => {
            let chosen = choose(first, Cabinet::Sealed(claim), true);
            let seal = close_letter(chosen);
            assert(seal <= u8(6))
        },
    }
}
