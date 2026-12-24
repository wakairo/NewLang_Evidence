struct GzState { mode: i32 }
struct GzFile { state: ptr<GzState>, owner: Allocation, life: LifetimeDomain }
fn gzclose(file: Option<GzFile>) -> i32 {
    match file {
        None => { i32(-2) },
        Some(f) => {
            let GzFile { state, owner, life } = f;
            let e = loan_exclusive_read(life) { |z| destroy(state, z) };
            deallocate(owner, erase_slot<GzState>(e));
            finalize_domain(life);
            i32(1)
        },
    }
}
fn main() -> unit { unit }
