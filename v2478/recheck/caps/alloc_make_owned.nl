struct S { n: u32 }
struct Owned { p: ptr<S>, owner: Allocation, life: LifetimeDomain }
fn fill(g: OneBacking, n: u32) -> Owned {
    let OneBacking { allocation, raw } = g;
    let d = lifetime_domain();
    let p = loan_read(d) { |l| initialize(into_slot<S>(raw), S { n: n }, l) };
    Owned { p: p, owner: allocation, life: d }
}
fn release(o: Owned) -> unit {
    let Owned { p, owner, life } = o;
    let e = loan_exclusive_read(life) { |z| destroy(p, z) };
    deallocate(owner, erase_slot<S>(e));
    finalize_domain(life)
}
fn main() -> unit { match try_allocate_one<S>() { None => { unit }, Some(g) => { let o = fill(g, u32(4)); release(o) }, } }
