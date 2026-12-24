struct T { a: u16, next: Option<ptr<T>> }
fn once(v: u8) -> u8 {
    let d = lifetime_domain();
    let out = match try_allocate_one<T>() { None => { u8(0) }, Some(gr) => { let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<T>(raw); let p = loan_read(d) { |z| initialize(s0, T { a: u16(4), next: Option<ptr<T>>::None }, z) }; let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<T>(e); deallocate(own, k); v }, };
    finalize_domain(d); out }
fn main() -> unit { let r = once(u8(3)); assert(r <= u8(3)); unit }
