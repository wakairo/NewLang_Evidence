struct A { n: u32 }
fn main() -> unit {
    match try_allocate_one<A>() {
        None => { unit },
        Some(g) => { let h = g; let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit },
    }
}
