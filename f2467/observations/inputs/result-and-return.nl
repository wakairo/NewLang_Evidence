fn classify() -> u8 {
    match try_allocate_one<u8>() {
        None => { return u8(19); },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            deallocate(allocation, raw);
            u8(71)
        },
    }
}
fn main() -> unit {
    let expect = match try_allocate_one<u16>() {
        None => { u8(19) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            deallocate(allocation, raw);
            u8(71)
        },
    };
    let actual = classify();
    assert(actual == expect)
}
