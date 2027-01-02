struct Node { a: usize }
struct Hold { at: ptr<Node>, mem: Allocation, life: LifetimeDomain }
sum Maybe { No, Got(Hold) }
fn end(h: Hold) -> unit { let Hold { at: p, mem: m, life: l } = h; let e = loan_exclusive_read(l) { |k| destroy(p, k) }; finalize_domain(l); deallocate(m, erase_slot<Node>(e)) }
fn make(v: usize) -> Maybe { match try_allocate_one<Node>() { None => { Maybe::No }, Some(g) => { let OneBacking { allocation, raw } = g; let m = allocation; let e = into_slot<Node>(raw); let d = lifetime_domain(); let p = loan_read(d) { |s| initialize(e, Node { a: v }, s) }; Maybe::Got(Hold { at: p, mem: m, life: d }) }, } }
fn f(c: u8) -> usize {
  match make(usize(1)) {
    No => { usize(2) },
    Got(h) => { end(h); if (c == u8(0)) { return usize(9); } else { unit }; usize(3) },
  }
}
export(c) fn go(c: u8) -> u8 {
  let v = f(c);
  let t = Array<u8,4>{u8(1), u8(1), u8(1), u8(1)};
  loan_read(t) { |q| if (v < usize(4)) { read(element(array_span(q), v)) } else { u8(0) } }
}
