struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, key: u32 }
fn drop(life: LifetimeDomain, p: ptr<Node>, own: Allocation) -> LifetimeDomain {
    let e = loan_exclusive_read(life) { |x| destroy(p, x) };
    deallocate(own, erase_slot<Node>(e));
    life
}
fn main() -> unit {
  match try_allocate_one<Node>() { None => { unit }, Some(ga) => {
    let ma = try_allocate_one<Node>();
    match ma { None => { let OneBacking { allocation, raw } = ga; deallocate(allocation, raw) }, Some(gb) => {
      let OneBacking { allocation, raw } = ga; let aa = allocation; let sa = into_slot<Node>(raw);
      {
        let OneBacking { allocation, raw } = gb; let ab = allocation; let sb = into_slot<Node>(raw);
        let life = lifetime_domain();
        let a = loan_read(life) { |s| initialize(sa, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, key: u32(7) }, s) };
        let b = loan_read(life) { |s| initialize(sb, Node { next: Option<ptr<Node>>::Some(a), prev: Option<ptr<Node>>::None, key: u32(9) }, s) };
        loan_read(life) { |s| let r = ref_from_ptr(write, a, s); store(r@prev, Option<ptr<Node>>::Some(b)) };
        let l2 = drop(life, b, ab); let k = loan_read(l2) { |s| let r = ref_from_ptr(read, a, s); read(r@key) }; assert(k == u32(7)); let e_a = loan_exclusive_read(l2) { |x| destroy(a, x) }; deallocate(aa, erase_slot<Node>(e_a)); finalize_domain(l2)
      }
    }, }
  }, }
}
