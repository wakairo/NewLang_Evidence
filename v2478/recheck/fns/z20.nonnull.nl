struct GzState { mode: i32 }
fn gzclose_r(file: ptr<GzState>, owner: Allocation, life: LifetimeDomain) -> i32 {
    let e = loan_exclusive_read(life) { |z| destroy(file, z) };
    deallocate(owner, erase_slot<GzState>(e));
    finalize_domain(life);
    i32(1)
}
fn gzclose_w(file: ptr<GzState>, owner: Allocation, life: LifetimeDomain) -> i32 {
    let e = loan_exclusive_read(life) { |z| destroy(file, z) };
    deallocate(owner, erase_slot<GzState>(e));
    finalize_domain(life);
    i32(2)
}
fn gzclose(file: ptr<GzState>, owner: Allocation, life: LifetimeDomain) -> i32 {
    let mode = loan_read(life) { |s| let r = ref_from_ptr(read, file, s); read(r@mode) };
    if (mode == i32(7247)) { gzclose_r(file, owner, life) } else { gzclose_w(file, owner, life) }
}
fn main() -> unit {
    match try_allocate_one<GzState>() {
        None => { unit },
        Some(g) => {
            let OneBacking { allocation, raw } = g;
            let d = lifetime_domain();
            let p = loan_read(d) { |s| initialize(into_slot<GzState>(raw), GzState { mode: i32(7247) }, s) };
            let x = gzclose(p, allocation, d);
            assert(x == i32(1));
            unit
        },
    }
}
