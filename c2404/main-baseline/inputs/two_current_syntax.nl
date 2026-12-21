struct D { value: u8 }
fn use_two() -> unit {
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
                    deallocate(allocation, raw);
                    deallocate(a1, r1);
                    unit
                },
            }
        },
    }
}
fn main() -> unit { use_two(); unit }
