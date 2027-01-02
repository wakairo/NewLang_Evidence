struct Page { v: u8 }
struct Own { at: ptr<Page>, mem: Allocation, life: LifetimeDomain, n: i32 }
export(c) fn go(n: usize, m: usize) -> u8 {
  let g = match try_allocate_one<Page>() { None => { return u8(0); }, Some(x) => { x }, };
  let OneBacking { allocation: m0, raw: w0 } = g; let l0 = lifetime_domain(); let t0 = into_slot<Page>(w0);
  let p0 = loan_read(l0) { |s| initialize(t0, Page { v: u8(9) }, s) };
  let z = loop (i = usize(0), k = Own { at: p0, mem: m0, life: l0, n: i32(1) }) {
    if (i >= n) { break k; } else { unit };
    let Own { at, mem, life, n: old } = k;
    continue(i + usize(1), Own { at: at, mem: mem, life: life, n: i32(0) });
  };
  let Own { at, mem, life, n: last } = z;
  let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(mem, erase_slot<Page>(e)); finalize_domain(life);
  let d = i32(100) / last; if (d > i32(0)) { u8(1) } else { u8(2) }
}
