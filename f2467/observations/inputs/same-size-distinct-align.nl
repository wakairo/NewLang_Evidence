struct Quartet { a: u8, b: u8, c: u8, d: u8, }

fn main() -> unit {
    let first = try_allocate_one<u32>();
    match first {
        None => { unit },
        Some(a) => {
            let OneBacking { allocation, raw } = a;
            deallocate(allocation, raw)
        },
    };
    let second = try_allocate_one<Quartet>();
    match second {
        None => { unit },
        Some(b) => {
            let OneBacking { allocation, raw } = b;
            deallocate(allocation, raw)
        },
    }
}
