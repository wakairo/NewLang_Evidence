struct ContrastDraft { value: u8 }

fn stage_contrast() -> u8 {
    match try_allocate_one<ContrastDraft>() {
        None => { u8(0) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let empty = into_slot<ContrastDraft>(raw);
            let life = lifetime_domain();
            let p = loan_read(life) { |stable|
                initialize(empty, ContrastDraft { value: u8(41) }, stable)
            };
            let actual = loan_read(life) { |stable|
                let saved = read(ref_from_ptr(read, p, stable));
                match try_allocate_one<u8>() {
                    None => { saved },
                    Some(second) => {
                        let OneBacking { allocation, raw } = second;
                        deallocate(allocation, raw);
                        saved
                    },
                }
            };
            let recovered = loan_exclusive_read(life) { |ending|
                destroy(p, ending)
            };
            let full_raw = erase_slot<ContrastDraft>(recovered);
            finalize_domain(life);
            deallocate(allocation, full_raw);
            actual@value
        },
    }
}

fn main() -> unit {
    let observed = stage_contrast();
    assert(observed == u8(41));
    unit
}
