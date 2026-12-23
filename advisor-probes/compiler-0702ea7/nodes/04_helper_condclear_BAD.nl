struct Node { v: u16, next: Option<ptr<Node>>, on: bool }
fn cl(a: ref<write,Node>) -> unit { store(a@next, Option<ptr<Node>>::None) }
fn no(a: ref<write,Node>) -> unit { store(a@on, true) }
fn clc(a: ref<write,Node>, c: bool) -> unit { if (c) { store(a@next, Option<ptr<Node>>::None) } else { unit } }

fn run(c: bool, n: usize) -> unit {
 match try_allocate_one<Node>() { None => { unit }, Some(g) => {
  let OneBacking { allocation, raw } = g; let ap = allocation; let sp = into_slot<Node>(raw);
  let d = lifetime_domain();
  let p = loan_read(d) { |s| initialize(sp, Node { v: u16(1), next: Option<ptr<Node>>::None, on: false }, s) };
  match try_allocate_one<Node>() { None => { unit }, Some(h) => {
   let OneBacking { allocation, raw } = h; let aq = allocation; let sq = into_slot<Node>(raw);
   let q = loan_read(d) { |s| initialize(sq, Node { v: u16(2), next: Option<ptr<Node>>::None, on: true }, s) };
   loan_read(d) { |s| let r = ref_from_ptr(write, p, s); store(r@next, Option<ptr<Node>>::Some(q)) };
loan_read(d) { |s| clc(ref_from_ptr(write, p, s), c) };
loan_read(d) { |s| let r = ref_from_ptr(read, p, s); match read(r@next) { None => { unit }, Some(k) => { let o = ref_from_ptr(read, k, s); let w = read(o@v); assert(w == u16(2)); unit } } };
   let eq = loan_exclusive_read(d) { |z| destroy(q, z) }; let mq = erase_slot<Node>(eq); deallocate(aq, mq);
   loan_read(d) { |s| let r = ref_from_ptr(read, p, s); match read(r@next) { None => { unit }, Some(k) => { let o = ref_from_ptr(read, k, s); let w = read(o@v); assert(w == u16(2)); unit } } };
   unit }, };
  let ep = loan_exclusive_read(d) { |z| destroy(p, z) }; let mp = erase_slot<Node>(ep); deallocate(ap, mp);
  finalize_domain(d); unit }, }
}
fn main() -> unit { run(true, usize(3)); run(false, usize(0)); unit }
