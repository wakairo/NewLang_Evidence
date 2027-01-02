// 検査は通るのに、Cを作る所で V1-BACKEND-UNSUPPORTED（main 7d3e04ad、段3の前も同じ）。持ち主が来ない直和を詰め直し、中身が積
struct N { k: u8 }
struct O { r: ptr<N>, a: Allocation, d: LifetimeDomain }
fn close(o: O) -> unit { let O { r, a, d } = o; let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
struct Q { p: u8, m: bool }
sum G { A(O), C(Q), }
export(c) fn go() -> u8 { let g0 = G::C(Q { p: u8(3), m: true }); let g = match g0 { A(o) => { G::A(o) }, C(v) => { G::C(v) }, }; match g { A(o) => { close(o); u8(1) }, C(v) => { v@p }, } }
fn main() -> unit { unit }
