struct D { value: u8 }
fn use_three() -> unit {
    match try_allocate_one<D>() {
        None => { unit },
        Some(g1) => {
            let OneBacking { allocation, raw } = g1;
            let a1 = allocation;
            let r1 = raw;
            match try_allocate_one<D>() {
                None => { deallocate(a1, r1); unit },
                Some(g2) => {
                    let OneBacking { allocation, raw } = g2;
                    let a2 = allocation;
                    let r2 = raw;
                    match try_allocate_one<D>() {
                        None => { deallocate(a2, r2); deallocate(a1, r1); unit },
                        Some(g3) => {
                            let OneBacking { allocation, raw } = g3;
                            deallocate(allocation, raw);
                            deallocate(a2, r2);
                            deallocate(a1, r1);
                            unit
                        },
                    }
                },
            }
        },
    }
}
fn main() -> unit { use_three(); unit }
