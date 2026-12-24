struct Conn { sock: i32 }
struct Data { conn: Option<ptr<Conn>>, n: u32 }
fn sock(r: ref<read,Data>, l: ref<read,LifetimeDomain>) -> i32 {
    match read(r@conn) {
        None => { i32(-1) },
        Some(p) => { let c = ref_from_ptr(read, p, l); read(c@sock) },
    }
}
fn main() -> unit {
    match try_allocate_one<Conn>() {
        None => { unit },
        Some(g) => {
            let OneBacking { allocation, raw } = g;
            let d = lifetime_domain();
            let p = loan_read(d) { |l| initialize(into_slot<Conn>(raw), Conn { sock: i32(3) }, l) };
            let v = Data { conn: Option<ptr<Conn>>::Some(p), n: u32(0) };
            let x = loan_read(d) { |l| loan_read(v) { |r| sock(r, l) } };
            assert(x == i32(3));
            let e = loan_exclusive_read(d) { |z| destroy(p, z) };
            deallocate(allocation, erase_slot<Conn>(e));
            finalize_domain(d);
            unit
        },
    }
}
