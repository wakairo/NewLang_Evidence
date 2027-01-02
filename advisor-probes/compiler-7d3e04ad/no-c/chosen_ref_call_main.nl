struct N { k: u8 }
fn getr(r: ref<read,N>) -> u8 { read(r@k) }
fn pick(a: ptr<N>, b: ptr<N>, c: bool, s: ref<read,LifetimeDomain>) -> u8 {
    let p = if (c) { a } else { b };
    let r = ref_from_ptr(read, p, s);
    getr(r)
}
fn go(c: bool) -> u8 {
    let d = lifetime_domain();
    let out = match try_allocate_one<N>() { None => { u8(0) }, Some(ga) => {
        let OneBacking { allocation: ma, raw: wa } = ga; let ea = into_slot<N>(wa);
        let a = loan_read(d) { |s| initialize(ea, N { k: u8(1) }, s) };
        let u = match try_allocate_one<N>() { None => { u8(0) }, Some(gb) => {
            let OneBacking { allocation: mb, raw: wb } = gb; let eb = into_slot<N>(wb);
            let b = loan_read(d) { |s| initialize(eb, N { k: u8(2) }, s) };
            let x = loan_read(d) { |s| pick(a, b, c, s) };
            let zb = loan_exclusive_read(d) { |x| destroy(b, x) }; deallocate(mb, erase_slot<N>(zb)); x
        }, };
        let za = loan_exclusive_read(d) { |x| destroy(a, x) }; deallocate(ma, erase_slot<N>(za)); u
    }, };
    finalize_domain(d); out
}
fn main() -> unit { let x = go(true); let y = go(false); unit }
