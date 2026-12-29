struct Backing { width: u64 }
struct Progress { turns: usize, seat: LifetimeDomain, mark: u8 }
fn observe(upper: bool) -> unit {
    match try_allocate_one<Backing>() {
        None => { unit },
        Some(gift) => {
            let OneBacking { allocation: own, raw: bytes } = gift;
            loan_read(bytes) { |s| storage_write_byte(s, usize(0), byte(u8(101))); unit };
            let first = Progress { turns: usize(0), seat: lifetime_domain(), mark: u8(11) };
            let last = loop (current = first) {
                let Progress { turns, seat, mark } = current;
                if (turns < usize(2)) {
                    continue(Progress { turns: turns + usize(1), seat: seat, mark: u8(42) });
                } else {
                    if (upper) {
                        loan_read(bytes) { |a|
                            storage_write_byte(a, usize(1), byte(u8(53)));
                            storage_write_byte(a, usize(2), byte(u8(97)));
                            unit
                        };
                        break Progress { turns: turns, seat: seat, mark: mark };
                    } else {
                        loan_read(bytes) { |b|
                            storage_write_byte(b, usize(1), byte(u8(149)));
                            storage_write_byte(b, usize(2), byte(u8(97)));
                            unit
                        };
                        break Progress { turns: turns, seat: seat, mark: mark };
                    }
                }
            };
            let a = loan_read(bytes) { |s| u8(storage_read_byte(s, usize(0))) };
            let b = loan_read(bytes) { |s| u8(storage_read_byte(s, usize(1))) };
            let c = loan_read(bytes) { |s| u8(storage_read_byte(s, usize(2))) };
            assert(a == u8(101) && c == u8(97));
            if (upper) { assert(b == u8(53)) } else { assert(b == u8(149)) };
            deallocate(own, bytes);
            let Progress { turns: count, seat: life, mark: final } = last;
            assert(count == usize(2) && final == u8(42));
            finalize_domain(life)
        },
    }
}
fn main() -> unit { observe(true); observe(false); }
