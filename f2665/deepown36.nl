struct N { k: u8, next: Option<ptr<N>> }
struct Own { r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8 }
fn close(o: Own) -> unit { let Own { r, a, d, n } = o; let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
fn pass(o: Own) -> Own { o }
fn write(o: Own) -> Own { let Own { r, a, d, n } = o; loan_read(d) { |t| let w = ref_from_ptr(write, r, t); store(w@k, n) }; Own { r: r, a: a, d: d, n: n } }
fn w2(o: Own) -> Own { write(write(o)) }
fn cnt(o: Own) -> Own { let Own { r, a, d, n } = o; Own { r: r, a: a, d: d, n: u8(9) } }
fn rd(o: Own) -> Own { let Own { r, a, d, n } = o; let v = loan_read(d) { |t| let w = ref_from_ptr(read, r, t); read(w@k) }; Own { r: r, a: a, d: d, n: v } }
fn ea(o: Own) -> Own { if (o@n < u8(3)) { return o; } else { unit }; o }
fn t0(o: Own) -> Own { write(o) }
fn t1(o: Own) -> Own { t0(t0(o)) }
fn t2(o: Own) -> Own { t1(t1(o)) }
fn t3(o: Own) -> Own { t2(t2(o)) }
fn t4(o: Own) -> Own { t3(t3(o)) }
fn t5(o: Own) -> Own { t4(t4(o)) }
fn t6(o: Own) -> Own { t5(t5(o)) }
fn t7(o: Own) -> Own { t6(t6(o)) }
fn t8(o: Own) -> Own { t7(t7(o)) }
fn main() -> unit { match try_allocate_one<N>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let d0 = lifetime_domain(); let s0 = into_slot<N>(raw); let p = loan_read(d0) { |t| initialize(s0, N { k: u8(1), next: Option<ptr<N>>::None }, t) }; let o0 = Own { r: p, a: allocation, d: d0, n: u8(0) }; close(t8(o0)) }, } }
