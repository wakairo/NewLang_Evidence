unchecked extern(c) fn host_out(k: u64, a: u64, b: u64) -> unit;
unchecked extern(c) fn host_out(k: u64, a: u64, b: u64) -> unit;
struct Node { port: u64, hits: u64, next: Option<ptr<Node>> }
export(c) fn pilot_main() -> unit {
 let g0 = match try_allocate_one<Node>() { None => {  return unit; }, Some(g) => { g }, };
 let OneBacking { allocation: o0, raw: w0 } = g0;
 let g1 = match try_allocate_one<Node>() { None => { deallocate(o0, w0);  return unit; }, Some(g) => { g }, };
 let OneBacking { allocation: o1, raw: w1 } = g1;
 let g2 = match try_allocate_one<Node>() { None => { deallocate(o0, w0); deallocate(o1, w1);  return unit; }, Some(g) => { g }, };
 let OneBacking { allocation: o2, raw: w2 } = g2;
 let life = lifetime_domain();
 let e0 = into_slot<Node>(w0); let p0 = loan_read(life) { |s| initialize(e0, Node { port: host_get(u64(0)), hits: u64(0), next: Option<ptr<Node>>::None }, s) };
 let e1 = into_slot<Node>(w1); let p1 = loan_read(life) { |s| initialize(e1, Node { port: host_get(u64(1)), hits: u64(0), next: Option<ptr<Node>>::None }, s) };
 let e2 = into_slot<Node>(w2); let p2 = loan_read(life) { |s| initialize(e2, Node { port: host_get(u64(2)), hits: u64(0), next: Option<ptr<Node>>::None }, s) };
 let m = host_get(u64(99));
 loan_read(life) { |s| let last = loop (i = u64(0), c = p0) { if (i >= m || i > u64(1000)) { break c; } else { unit }; let op = host_get(i); let r = ref_from_ptr(write, c, s); store(r@hits, op); continue(i + u64(1), if (op == u64(1)) { p1 } else { c }); }; unit };
 let x0 = loan_exclusive_read(life) { |e| destroy(p0, e) }; deallocate(o0, erase_slot<Node>(x0));
 let x1 = loan_exclusive_read(life) { |e| destroy(p1, e) }; deallocate(o1, erase_slot<Node>(x1));
 let x2 = loan_exclusive_read(life) { |e| destroy(p2, e) }; deallocate(o2, erase_slot<Node>(x2));
 finalize_domain(life)
}
