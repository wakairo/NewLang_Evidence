fn zcfree(owner: Allocation, raw: Storage) -> unit {
    deallocate(owner, raw);
    unit
}
fn main() -> unit {
    match try_allocate_one<u32>() {
        None => { unit },
        Some(g) => { let OneBacking { allocation, raw } = g; zcfree(allocation, raw); unit },
    }
}
