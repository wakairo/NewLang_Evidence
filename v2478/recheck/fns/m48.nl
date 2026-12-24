struct Timespec { sec: i64, nsec: i64 }
fn clock_nanosleep(clock: i32, flags: i32, req: ref<read,Timespec>, rem: Option<ptr<Timespec>>, s: ref<read,LifetimeDomain>) -> i32 {
    let left = read(req@sec);
    match rem {
        None => { unit },
        Some(p) => { let w = ref_from_ptr(write, p, s); store(w@sec, left) },
    };
    i32(4)
}
fn syscall_ret(r: i32) -> i32 { if (r < i32(0)) { i32(-1) } else { r } }
fn nanosleep(req: ref<read,Timespec>, rem: Option<ptr<Timespec>>, s: ref<read,LifetimeDomain>) -> i32 {
    let r = clock_nanosleep(i32(0), i32(0), req, rem, s);
    if (r < i32(0)) { i32(-1) } else { syscall_ret(i32(0) - r) }
}
fn main() -> unit {
    let d = lifetime_domain();
    let t = Timespec { sec: i64(2), nsec: i64(0) };
    let x = loan_read(d) { |s| loan_read(t) { |r| nanosleep(r, Option<ptr<Timespec>>::None, s) } };
    assert(x == i32(-1));
    finalize_domain(d);
    unit
}
