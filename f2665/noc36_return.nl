// 検査は通るのに、Cを作る所で V1-BACKEND-UNSUPPORTED（main 7d3e04ad、段3の前も同じ）。来る腕が全部 return し、残るのは来ない腕だけ
struct N { k: u8 }
struct O { r: ptr<N>, a: Allocation, d: LifetimeDomain }
fn close(o: O) -> unit { let O { r, a, d } = o; let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
sum G { A(O), C(u8), }
export(c) fn go() -> u8 { let g = G::C(u8(1)); let z = match g { A(o) => { close(o); u8(1) }, C(v) => { return v; }, }; z }
fn main() -> unit { unit }
