struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, key: u32 }

fn main() -> unit {
    let ga = match try_allocate_one<Node>() { None => {  return unit; }, Some(p) => { p }, };
    let gb = match try_allocate_one<Node>() { None => { let OneBacking { allocation, raw } = ga; deallocate(allocation, raw); return unit; }, Some(p) => { p }, };
    let OneBacking { allocation, raw } = ga;
    let xa = allocation; let sa = into_slot<Node>(raw);
    { let OneBacking { allocation, raw } = gb;
      let xb = allocation; let sb = into_slot<Node>(raw);
      let life = lifetime_domain();
      let a = loan_read(life) { |s| initialize(sa, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, key: u32(7) }, s) };
      let b = loan_read(life) { |s| initialize(sb, Node { next: Option<ptr<Node>>::Some(a), prev: Option<ptr<Node>>::None, key: u32(9) }, s) };
      let c = match try_allocate_one<Node>() { None => { let eb = loan_exclusive_read(life) { |x| destroy(b, x) }; deallocate(xb, erase_slot<Node>(eb));let ea = loan_exclusive_read(life) { |x| destroy(a, x) }; deallocate(xa, erase_slot<Node>(ea)); finalize_domain(life); return unit; }, Some(p) => { p }, }; loan_read(life) { |s| let r = ref_from_ptr(write, a, s); store(r@prev, Option<ptr<Node>>::Some(b)) }; { let OneBacking { allocation, raw } = c; deallocate(allocation, raw) }; let o = lifetime_domain(); let k = loan_read(o) { |s| let r = ref_from_ptr(read, a, s); read(r@key) }; finalize_domain(o); let eb = loan_exclusive_read(life) { |x| destroy(b, x) }; deallocate(xb, erase_slot<Node>(eb));let ea = loan_exclusive_read(life) { |x| destroy(a, x) }; deallocate(xa, erase_slot<Node>(ea)); finalize_domain(life)
    }
}
