struct Binary { payload: u64 }
struct Frame { domain: LifetimeDomain, step: usize }
fn run(go_home: bool) -> usize {
    match try_allocate_one<Binary>() {
        None => { usize(8) },
        Some(gift) => {
            let OneBacking { allocation: keep, raw: memory } = gift;
            let start = Frame { domain: lifetime_domain(), step: usize(0) };
            let last = loop (state = start) {
                let Frame { domain, step } = state;
                if (step < usize(3)) {
                    continue(Frame { domain: domain, step: step + usize(1) });
                } else {
                    if (go_home) {
                        deallocate(keep, memory);
                        finalize_domain(domain);
                        return usize(49);
                    } else {
                        loan_read(memory) { |b|
                            storage_write_byte(b, usize(3), byte(u8(72)));
                            unit
                        };
                        break Frame { domain: domain, step: step };
                    }
                }
            };
            let byte_seen = loan_read(memory) { |a| u8(storage_read_byte(a, usize(3))) };
            assert(byte_seen == u8(72));
            deallocate(keep, memory);
            let Frame { domain: last_domain, step: count } = last;
            assert(count == usize(3));
            finalize_domain(last_domain);
            usize(72)
        },
    }
}
fn main() -> unit {
    let early = run(true);
    let full = run(false);
    assert(early == usize(49) || early == usize(8));
    assert(full == usize(72) || full == usize(8));
}
