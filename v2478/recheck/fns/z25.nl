struct GzState { mode: i32, how: i32, have: u32, direct: i32 }
fn gz_look(state: ref<write,GzState>) -> i32 { store(state@how, i32(1)); store(state@direct, i32(1)); i32(0) }
fn gzdirect(file: Option<ptr<GzState>>, s: ref<read,LifetimeDomain>) -> i32 {
    match file {
        None => { i32(0) },
        Some(p) => {
            let state = ref_from_ptr(write, p, s);
            if (read(state@mode) == i32(7247)) {
                if (read(state@how) == i32(0)) {
                    if (read(state@have) == u32(0)) { let ignored = gz_look(state); unit } else { unit }
                } else { unit }
            } else { unit };
            if (read(state@direct) == i32(1)) { i32(1) } else { i32(0) }
        },
    }
}
fn main() -> unit {
    match try_allocate_one<GzState>() {
        None => { unit },
        Some(g) => {
            let OneBacking { allocation, raw } = g;
            let d = lifetime_domain();
            let p = loan_read(d) { |s| initialize(into_slot<GzState>(raw), GzState { mode: i32(7247), how: i32(0), have: u32(0), direct: i32(0) }, s) };
            let x = loan_read(d) { |s| gzdirect(Option<ptr<GzState>>::Some(p), s) };
            assert(x == i32(1));
            let y = loan_read(d) { |s| gzdirect(Option<ptr<GzState>>::None, s) };
            assert(y == i32(0));
            let e = loan_exclusive_read(d) { |z| destroy(p, z) };
            deallocate(allocation, erase_slot<GzState>(e));
            finalize_domain(d);
            unit
        },
    }
}
