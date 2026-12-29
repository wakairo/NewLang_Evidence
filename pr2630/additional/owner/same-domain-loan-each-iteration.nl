struct Batch { clock: LifetimeDomain, count: usize, tag: u8 }
fn main() -> unit {
    match try_allocate_one<u8>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation: a, raw: raw } = grant;
            let slot = into_slot<u8>(raw);
            let d = lifetime_domain();
            let item = loan_read(d) { |s| initialize(slot, u8(61), s) };
            let initial = Batch { clock: d, count: usize(0), tag: u8(17) };
            let end = loop (working = initial) {
                let Batch { clock, count, tag } = working;

            let material = loan_read(clock) { |s| read(ref_from_ptr(read, item, s)) };
            assert(material == u8(61));
            if (count < usize(4)) {
                    let next = Batch { clock: clock, count: count + usize(1), tag: u8(74) };
                    continue(next);
                } else {
                    break Batch { clock: clock, count: count, tag: tag };
                }
            };
            let Batch { clock: final, count: passes, tag: label } = end;
            let extracted = loan_read(final) { |s| read(ref_from_ptr(read, item, s)) };
            assert(extracted == u8(61) && label == u8(74) && passes == usize(4));

            let empty = loan_exclusive_read(final) { |s| destroy(item, s) };
            finalize_domain(final);
            deallocate(a, erase_slot<u8>(empty))

        },
    }
}
