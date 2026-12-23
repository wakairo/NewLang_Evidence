struct Node { v: u16, next: Option<ptr<Node>>, on: bool }

fn run(c: bool, n: usize) -> unit {
 match try_allocate_one<Node>() { None => { unit }, Some(g) => {
  let OneBacking { allocation, raw } = g; let ap = allocation; let sp = into_slot<Node>(raw);
  let d = lifetime_domain();
  let p = loan_read(d) { |s| initialize(sp, Node { v: u16(1), next: Option<ptr<Node>>::None, on: false }, s) };
  match try_allocate_one<Node>() { None => { unit }, Some(h) => {
   let OneBacking { allocation, raw } = h; let aq = allocation; let sq = into_slot<Node>(raw);
   let q = loan_read(d) { |s| initialize(sq, Node { v: u16(2), next: Option<ptr<Node>>::None, on: true }, s) };
   loan_read(d) { |s| let r = ref_from_ptr(write, p, s); store(r@next, Option<ptr<Node>>::Some(q)) };
let total = loan_read(d) { |s| loop (cur = Option<ptr<Node>>::Some(p), k = usize(0)) { match cur { None => { break k; }, Some(x) => { let r = ref_from_ptr(read, x, s); if (k < usize(5)) { continue(read(r@next), k + usize(1)); } else { break k; } }, } } }; assert(total == usize(2));
loan_read(d) { |s| let r = ref_from_ptr(write, p, s); store(r@next, Option<ptr<Node>>::None) };
   let eq = loan_exclusive_read(d) { |z| destroy(q, z) }; let mq = erase_slot<Node>(eq); deallocate(aq, mq);
      unit }, };
  let ep = loan_exclusive_read(d) { |z| destroy(p, z) }; let mp = erase_slot<Node>(ep); deallocate(ap, mp);
  finalize_domain(d); unit }, }
}
fn main() -> unit { run(true, usize(3)); run(false, usize(0)); unit }
