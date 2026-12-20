struct ContrastDraft { value: u8 }
sum ContrastOutcome { Missing, Present(ContrastDraft) }

fn stage_contrast() -> ContrastOutcome {
    match try_allocate_one<u8>() {
        None => { ContrastOutcome::Missing },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let empty = into_slot<u8>(raw);
            let life = lifetime_domain();
            let p = loan_read(life) { |stable|
                initialize(empty, u8(41), stable)
            };
            let old = loan_read(life) { |stable|
                replace(ref_from_ptr(write, p, stable), u8(42))
            };
            assert(old == u8(41));
            let actual = loan_read(life) { |stable|
                let current = ref_from_ptr(read, p, stable);
                read(current)
            };
            let recovered = loan_exclusive_read(life) { |ending|
                destroy(p, ending)
            };
            let full_raw = erase_slot<u8>(recovered);
            finalize_domain(life);
            deallocate(allocation, full_raw);
            ContrastOutcome::Present(ContrastDraft { value: actual })
        },
    }
}

fn main() -> unit {
    let result = stage_contrast();
    let observed = match result {
        Missing => { u8(0) },
        Present(actual) => { actual@value },
    };
    unit
}
