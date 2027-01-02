struct Page { v: u8 }
struct Own { at: ptr<Page>, mem: Allocation, life: LifetimeDomain, n: u8 }
fn made(g: OneBacking, n: u8) -> Own { let OneBacking { allocation: m0, raw: w0 } = g; let l0 = lifetime_domain(); let t0 = into_slot<Page>(w0);
  let p0 = loan_read(l0) { |s| initialize(t0, Page { v: u8(9) }, s) }; Own { at: p0, mem: m0, life: l0, n: n } }
fn renumber(k: Own, n: u8) -> Own { let Own { at, mem, life, n: old } = k; Own { at: at, mem: mem, life: life, n: n } }
export(c) fn go(n: usize) -> u8 {
  let g = match try_allocate_one<Page>() { None => { return u8(0); }, Some(x) => { x }, };
  let Own { at, mem, life, n: last } = loop (i = usize(0), k = made(g, u8(3))) {
    if (i >= n) { break k; } else { unit };
    continue(i + usize(1), renumber(k, u8({ i % usize(200) })));
  };
  let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(mem, erase_slot<Page>(e)); finalize_domain(life);
  match try_heap_array<u8>(usize(4)) { None => { u8(0) }, Some(h) => {
    let r = loan_read(h) { |s| read(element(array_span(s), usize(last))) }; release_heap(h); r }, }
}
fn main() -> unit { unit }
