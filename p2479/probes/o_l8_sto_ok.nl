struct Pair { s: Storage, a: Allocation }
fn id(p: Pair) -> Pair { p }
fn main() -> unit {
    match try_allocate_one<u32>() {
        None => { unit },
        Some(seed) => {
            let OneBacking { allocation, raw } = seed;
            let Pair { s, a } = id(Pair { s: raw, a: allocation });
            deallocate(a, s)
        },
    }
}
