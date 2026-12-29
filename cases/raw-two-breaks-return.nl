struct Record { data: u64 }
struct Carry { tag: u8, life: LifetimeDomain }
fn run(mode: u8) -> usize {
    match try_allocate_one<Record>() {
        None => { usize(200) },
        Some(gift) => {
            let OneBacking { allocation, raw } = gift;
            loan_read(raw) { |w| storage_write_byte(w, usize(0), byte(u8(17))); unit };
            let initial = Carry { tag: u8(0), life: lifetime_domain() };
            let result = loop (i = usize(0), count = usize(4), holder = initial) {
                let Carry { tag, life } = holder;
                if (i < usize(2)) {
                    if (mode == u8(1)) {
                        continue(i + usize(1), usize(27), Carry { tag: u8(65), life: life });
                    } else {
                        continue(i + usize(1), usize(38), Carry { tag: u8(76), life: life });
                    }
                } else {
                    if (mode == u8(2)) {
                        assert(tag == u8(76) && count == usize(38));
                        finalize_domain(life);
                        deallocate(allocation, raw);
                        return usize(88);
                    } else {
                        if (mode == u8(1)) {
                            assert(tag == u8(65) && count == usize(27));
                            loan_read(raw) { |a|
                                storage_write_byte(a, usize(1), byte(u8(99)));
                                storage_write_byte(a, usize(2), byte(u8(52)));
                                unit
                            };
                            break Carry { tag: tag, life: life };
                        } else {
                            assert(tag == u8(76) && count == usize(38));
                            loan_read(raw) { |b|
                                storage_write_byte(b, usize(1), byte(u8(99)));
                                storage_write_byte(b, usize(2), byte(u8(143)));
                                unit
                            };
                            break Carry { tag: tag, life: life };
                        }
                    }
                }
            };
            let x = loan_read(raw) { |r| u8(storage_read_byte(r, usize(0))) };
            let y = loan_read(raw) { |r| u8(storage_read_byte(r, usize(1))) };
            let z = loan_read(raw) { |r| u8(storage_read_byte(r, usize(2))) };
            assert(x == u8(17) && y == u8(99));
            let Carry { tag: t, life: end } = result;
            if (mode == u8(1)) { assert(z == u8(52) && t == u8(65)) }
            else { assert(z == u8(143) && t == u8(76)) };
            finalize_domain(end);
            deallocate(allocation, raw);
            usize(35)
        },
    }
}
fn main() -> unit {
    let a = run(u8(0)); let b = run(u8(1)); let c = run(u8(2));
    assert(a == usize(35) || a == usize(200));
    assert(b == usize(35) || b == usize(200));
    assert(c == usize(88) || c == usize(200))
}
