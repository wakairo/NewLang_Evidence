struct Kept { owner: Allocation, seen: u8 }
fn main() -> unit {
    match try_allocate_one<u8>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let k = Kept { owner: allocation, seen: u8(1) };
            let Kept { owner, seen } = k;
            assert(seen == u8(1));
            deallocate(owner, raw);
            unit
        },
    }
}
