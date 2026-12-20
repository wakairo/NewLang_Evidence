struct ContrastDraft { value: u8 }

fn stage_contrast(input: u8) -> u8 {
    match try_allocate_one<ContrastDraft>() {
        None => { u8(0) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let empty = into_slot<ContrastDraft>(raw);
            let life = lifetime_domain();
            let p = loan_read(life) { |stable|
                initialize(empty, ContrastDraft { value: input }, stable)
            };
            let actual = loan_read(life) { |stable|
                let current = ref_from_ptr(read, p, stable);
                read(current)
            };
            let recovered = loan_exclusive_read(life) { |ending|
                destroy(p, ending)
            };
            let full_raw = erase_slot<ContrastDraft>(recovered);
            finalize_domain(life);
            deallocate(allocation, full_raw);
            let wide = usize(actual@value);
            if (wide < usize(255)) { u8(wide + usize(1)) } else { u8(0) }
        },
    }
}

fn main() -> unit {
    let first = stage_contrast(u8(41));
    let edge = stage_contrast(u8(255));
    assert(first == u8(42));
    assert(edge == u8(0));
}
