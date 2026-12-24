fn zcfree(grant: OneBacking) -> unit {
    let OneBacking { allocation, raw } = grant;
    deallocate(allocation, raw);
    unit
}
fn main() -> unit {
    match try_allocate_one<u32>() {
        None => { unit },
        Some(g) => { zcfree(g); unit },
    }
}
