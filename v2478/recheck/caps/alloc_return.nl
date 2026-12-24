struct S { n: u32 }
fn drop_one(p: ptr<S>, owner: Allocation, life: LifetimeDomain) -> unit {
    let e = loan_exclusive_read(life) { |z| destroy(p, z) };
    deallocate(owner, erase_slot<S>(e));
    finalize_domain(life)
}
fn main() -> unit { unit }
