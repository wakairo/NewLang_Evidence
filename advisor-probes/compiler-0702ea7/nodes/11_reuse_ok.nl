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
let eq = loan_exclusive_read(d) { |z| let (old, e) = take(q, z); let ov = old; let vv = loan_read(ov) { |rr| read(rr@v) }; assert(vv == u16(2)); e };
let q2 = loan_read(d) { |s| initialize(eq, Node { v: u16(2), next: Option<ptr<Node>>::None, on: true }, s) };
loan_read(d) { |s| let r = ref_from_ptr(write, p, s); store(r@next, Option<ptr<Node>>::Some(q2)) };
loan_read(d) { |s| let r = ref_from_ptr(read, p, s); match read(r@next) { None => { unit }, Some(k) => { let o = ref_from_ptr(read, k, s); let w = read(o@v); assert(w == u16(2)); unit } } };
loan_read(d) { |s| let r = ref_from_ptr(write, p, s); store(r@next, Option<ptr<Node>>::None) };
   let e2 = loan_exclusive_read(d) { |z| destroy(q2, z) }; let mq = erase_slot<Node>(e2); deallocate(aq, mq);
   loan_read(d) { |s| let r = ref_from_ptr(read, p, s); match read(r@next) { None => { unit }, Some(k) => { let o = ref_from_ptr(read, k, s); let w = read(o@v); assert(w == u16(2)); unit } } };
   unit }, };
  let ep = loan_exclusive_read(d) { |z| destroy(p, z) }; let mp = erase_slot<Node>(ep); deallocate(ap, mp);
  finalize_domain(d); unit }, }
}
fn main() -> unit { run(true, usize(3)); run(false, usize(0)); unit }
