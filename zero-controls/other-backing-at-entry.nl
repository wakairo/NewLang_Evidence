struct Mark { key: u8 }
struct Ticket { address: ptr<Mark>, token: Allocation, home: LifetimeDomain, n: usize }
fn main() -> unit {
    match try_allocate_one<Mark>() {
        None => { unit },
        Some(first) => {
            let OneBacking { allocation: original, raw: original_raw } = first;
            match try_allocate_one<Mark>() {
                None => { deallocate(original, original_raw) },
                Some(second) => {
                    let OneBacking { allocation: other, raw: other_raw } = second;
                    let place = into_slot<Mark>(original_raw);
                    let source = lifetime_domain();
                    let address = loan_read(source) { |d| initialize(place, Mark { key: u8(61) }, d) };
                    let packed = Ticket { address: address, token: other, home: source, n: usize(0) };
                    let result = loop (i = usize(0), ticket = packed) {
                        let Ticket { address, token, home, n } = ticket;
                        if (i < usize(2)) {
                            continue(i + usize(1), Ticket { address: address, token: token, home: home, n: i + usize(1) });
                        } else {
                            break Ticket { address: address, token: token, home: home, n: n };
                        }
                    };
                    let Ticket { address, token, home, n } = result;
                    let empty = loan_exclusive_read(home) { |d| destroy(address, d) };
                    finalize_domain(home);
                    deallocate(original, erase_slot<Mark>(empty));
                    deallocate(token, other_raw)
                },
            }
        },
    }
}
