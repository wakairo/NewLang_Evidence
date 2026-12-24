struct S { n: u32 }
struct Owned { p: ptr<S>, owner: Allocation, life: LifetimeDomain }
sum Made { Failed, Good(Owned) }
fn make(n: u32) -> Made {
    match try_allocate_one<S>() {
        None => { Made::Failed },
        Some(g) => {
            let OneBacking { allocation, raw } = g;
            let d = lifetime_domain();
            let p = loan_read(d) { |l| initialize(into_slot<S>(raw), S { n: n }, l) };
            Made::Good(Owned { p: p, owner: allocation, life: d })
        },
    }
}
fn release(o: Owned) -> unit {
    let Owned { p, owner, life } = o;
    let e = loan_exclusive_read(life) { |z| destroy(p, z) };
    deallocate(owner, erase_slot<S>(e));
    finalize_domain(life)
}
fn main() -> unit { match make(u32(4)) { Failed => { unit }, Good(o) => { release(o) } } }
