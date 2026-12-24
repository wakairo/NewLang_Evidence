struct Pair { s: Storage, a: Allocation }
struct Slab { life: LifetimeDomain, at: ptr<u32>, own: Allocation }
fn free(p: Pair) -> unit { let Pair { s, a } = p; deallocate(a, s) }
fn fill(p: Pair, v: u32) -> Slab {
    let Pair { s, a } = p; let life = lifetime_domain();
    let slot = into_slot<u32>(s);
    let at = loan_read(life) { |x| initialize(slot, v, x) };
    Slab { life: life, at: at, own: a }
}
fn empty(s: Slab) -> Pair {
    let Slab { life, at, own } = s;
    let e = loan_exclusive_read(life) { |x| destroy(at, x) };
    finalize_domain(life);
    Pair { s: erase_slot<u32>(e), a: own }
}
fn main() -> unit {
    match try_allocate_one<u32>() {
        None => { unit },
        Some(seed) => {
            let OneBacking { allocation, raw } = seed;
            free(empty(fill(Pair { s: raw, a: allocation }, u32(5))))
        },
    }
}
