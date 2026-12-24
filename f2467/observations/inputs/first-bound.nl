fn main() -> unit {
    let first = try_allocate_one<u8>();
    match first {
        None => { unit },
        Some(a) => {
            let OneBacking { allocation, raw } = a;
            deallocate(allocation, raw)
        },
    };
    match try_allocate_one<u32>() {
        None => { unit },
        Some(b) => {
            let OneBacking { allocation, raw } = b;
            deallocate(allocation, raw)
        },
    }
}
