struct Counter { amount: u8, step: u8 }
sum Read { Fresh(Counter), Failed, }
fn cycle(first: u8) -> Read {
    match try_allocate_one<Counter>() {
        None => { Read::Failed },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let empty = into_slot<Counter>(raw);
            let life = lifetime_domain();
            let p = loan_read(life) { |stable| initialize(empty, Counter { amount: first, step: u8(2) }, stable) };
            let old = loan_read(life) { |stable|
                let r = ref_from_ptr(write, p, stable);
                store(r@step, u8(5));
                replace(r@amount, u8(40))
            };
            let now = loan_read(life) { |stable| read(ref_from_ptr(read, p, stable)) };
            let vacant = loan_exclusive_read(life) { |ending| destroy(p, ending) };
            let full = erase_slot<Counter>(vacant);
            finalize_domain(life);
            deallocate(allocation, full);
            if (old == first) { Read::Fresh(now) } else { Read::Failed }
        },
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match cycle(x) {
        Failed => { usize(4242) },
        Fresh(c) => { usize(c@amount) + usize(c@step) },
    }
}
