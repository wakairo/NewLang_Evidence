struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, key: u32 }
struct Shared { life: LifetimeDomain, root: ptr<Node>, own: Allocation }
fn cut(s: Shared, p: ptr<Node>, o: Allocation) -> Shared { let Shared { life, root, own } = s; let e = loan_exclusive_read(life) { |x| destroy(p, x) }; deallocate(o, erase_slot<Node>(e)); Shared { life: life, root: root, own: own } }
fn end(s: Shared) -> u32 { let Shared { life, root, own } = s; let k = loan_read(life) { |s| let r = ref_from_ptr(read, root, s); read(r@key) }; let e_root = loan_exclusive_read(life) { |x| destroy(root, x) }; deallocate(own, erase_slot<Node>(e_root)); finalize_domain(life); k }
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
        let k = end(cut(Shared { life: life, root: b, own: aa }, a, ab)); assert(k == u32(9));
      }
    }, }
  }, }
}
