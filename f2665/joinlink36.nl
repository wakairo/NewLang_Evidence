// 両方の腕で同じlinkを置き、合流の後に別の欄へ書く。正しいが P3-INTERNAL（main 7d3e04ad、段3の前の 58115127 も同じ）
struct N { k: u8, next: Option<ptr<N>> }
struct Own { r: ptr<N>, a: Allocation, d: LifetimeDomain }
fn close(o: Own) -> unit { let Own { r, a, d } = o; 
  let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
fn f(x: Own, q: ptr<N>, c: bool) -> Own { let x1 = if (c) { let Own { r, a, d } = x; loan_read(d) { |t| let w = ref_from_ptr(write, r, t); store(w@next, Option<ptr<N>>::Some(q)) }; Own { r: r, a: a, d: d } } 
  else { let Own { r, a, d } = x; loan_read(d) { |t| let w = ref_from_ptr(write, r, t); store(w@next, Option<ptr<N>>::Some(q)) }; Own { r: r, a: a, d: d } }; 
  let x2 = { let Own { r, a, d } = x1; loan_read(d) { |t| let w = ref_from_ptr(write, r, t); store(w@k, u8(3)) }; Own { r: r, a: a, d: d } }; x2 }
fn main() -> unit { unit }
