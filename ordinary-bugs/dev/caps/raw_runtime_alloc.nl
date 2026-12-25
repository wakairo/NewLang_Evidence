fn main() -> unit {
    match try_allocate(usize(16), usize(1)) {
        None => { unit },
        Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit },
    }
}
