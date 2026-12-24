fn release_first() -> unit {
    match try_allocate_one<u8>() {
        None => { unit },
        Some(a) => {
            let OneBacking { allocation, raw } = a;
            deallocate(allocation, raw)
        },
    }
}

fn main() -> unit {
    release_first();
    let second = try_allocate_one<u32>();
    match second {
        None => { unit },
        Some(b) => {
            let OneBacking { allocation, raw } = b;
            deallocate(allocation, raw)
        },
    }
}
