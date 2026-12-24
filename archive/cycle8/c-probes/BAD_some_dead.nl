struct Record { amount: u8, next: Option<ptr<Record>>, other: u8, }
sum Route { First, Second }

fn main() -> unit {
    let route = match try_allocate_one<u8>() {
        None => { Route::Second },
        Some(control) => {
            let OneBacking { allocation, raw } = control;
            deallocate(allocation, raw);
            Route::First
        },
    };
    let pick = match route { First => { true }, Second => { false }, };
    let shared = lifetime_domain();
    match try_allocate_one<Record>() {
        None => { unit },
        Some(first) => {
            let OneBacking { allocation, raw } = first;
            let left_allocation = allocation;
            let left_slot = into_slot<Record>(raw);
            let left = loan_read(shared) { |stable|
                initialize(left_slot,
                    Record { amount: u8(61), next: Option<ptr<Record>>::None,
                             other: u8(0) }, stable)
            };
            match try_allocate_one<Record>() {
                None => { let e1 = loan_exclusive_read(shared) { |z| destroy(left, z) }; deallocate(left_allocation, erase_slot<Record>(e1)); unit },
                Some(second) => {
                    let OneBacking { allocation, raw } = second;
                    let right_slot = into_slot<Record>(raw);
                    let right = loan_read(shared) { |stable|
                        initialize(right_slot,
                            Record { amount: u8(173), next: Option<ptr<Record>>::Some(left),
                                     other: u8(0) }, stable)
                    };
                    let link = if (pick) {
                        Option<ptr<Record>>::Some(left)
                    } else {
                        Option<ptr<Record>>::Some(right)
                    };
                    loan_read(shared) { |stable| let node = ref_from_ptr(write, right, stable); store(node@next, Option<ptr<Record>>::None); unit };
                    loan_read(shared) { |stable|
                        match link {
                            None => { unit },
                            Some(target) => {
                                let node = ref_from_ptr(write, target, stable);
                                store(node@next, Option<ptr<Record>>::Some(left));
                                unit
                            },
                        }
                    };
                    let e0 = loan_exclusive_read(shared) { |z| destroy(left, z) };
                    deallocate(left_allocation, erase_slot<Record>(e0));
                    let seenright = loan_read(shared) { |stable|
                        let from = ref_from_ptr(read, right, stable);
                        match read(from@next) {
                            None => { u8(7) },
                            Some(q) => { let t = ref_from_ptr(read, q, stable); read(t@amount) },
                        }
                    };
                    let empty = loan_exclusive_read(shared) { |z| destroy(right, z) };
                    deallocate(allocation, erase_slot<Record>(empty));
                    unit
                },
            };
            unit
        },
    };
    finalize_domain(shared);
    unit
}
