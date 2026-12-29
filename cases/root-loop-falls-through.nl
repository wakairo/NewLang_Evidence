struct Mark { key: u8 }
struct Ticket { turn: usize, home: LifetimeDomain, address: ptr<Mark>, backing: Allocation }
fn walk(left: bool, stop: bool) -> usize {
    match try_allocate_one<Mark>() {
        None => { usize(201) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let vacant = into_slot<Mark>(raw);
            let governing = lifetime_domain();
            let ptr0 = loan_read(governing) { |e| initialize(vacant, Mark { key: u8(61) }, e) };
            let packed = Ticket { turn: usize(3), home: governing, address: ptr0, backing: allocation };
            let answer = loop (i = usize(0), carry = packed, code = usize(0)) {
                let Ticket { turn, home, address, backing } = carry;
                if (i < usize(2)) {
                    let still = loan_read(home) { |d|
                        let field = ref_from_ptr(read, address, d);
                        read(field@key)
                    };
                    assert(still == u8(61));
                    if (left) {
                        continue(i + usize(1), Ticket { turn: usize(21), home: home, address: address, backing: backing }, usize(81));
                    } else {
                        continue(i + usize(1), Ticket { turn: usize(32), home: home, address: address, backing: backing }, usize(92));
                    }
                } else {
                    if (left) {
                        assert(turn == usize(21) && code == usize(81))
                    } else {
                        assert(turn == usize(32) && code == usize(92))
                    };
                    if (stop) {
                        let hole = loan_exclusive_read(home) { |d| destroy(address, d) };
                        let dead = erase_slot<Mark>(hole);
                        finalize_domain(home);
                        deallocate(backing, dead);
                        return usize(153);
                    } else {
                        let Ticket { turn: marker, home: last, address: remembered, backing: acquired } = Ticket { turn: code, home: home, address: address, backing: backing };
                        let slot = loan_exclusive_read(last) { |d| destroy(remembered, d) };
                        let vacant = erase_slot<Mark>(slot);
                        finalize_domain(last);
                        deallocate(acquired, vacant)
                    }
                }
            };
            let Ticket { turn: result, home: last, address: place, backing: token } = answer;
            let key = loan_read(last) { |d| let a = ref_from_ptr(read, place, d); read(a@key) };
            assert(key == u8(61));
            let hole = loan_exclusive_read(last) { |d| destroy(place, d) };
            let dead = erase_slot<Mark>(hole);
            finalize_domain(last);
            deallocate(token, dead);
            result
        },
    }
}
fn main() -> unit {
    let a = walk(true, true);
    let b = walk(false, false);
    let c = walk(true, false);
    assert(a == usize(153) || a == usize(201));
    assert(b == usize(92) || b == usize(201));
    assert(c == usize(81) || c == usize(201))
}
