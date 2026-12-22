fn main() -> unit {
    let value = u8(7);
    let seen = loan_read(value) { |held| read(held) };
    match try_allocate_one<u8>() {
        None => { assert(seen == u8(7)); unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            deallocate(allocation, raw);
            assert(seen == u8(7));
            unit
        },
    }
}
