fn main() -> unit {
    match try_allocate_one<u16>() {
        None => { unit },
        Some(g) => {
            let h = match try_allocate_one<u16>() {
                None => { g },
                Some(x) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); x },
            };
            let OneBacking { allocation, raw } = h;
            deallocate(allocation, raw)
        },
    }
}
