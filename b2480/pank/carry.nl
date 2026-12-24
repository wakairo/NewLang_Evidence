struct Node { next: Option<ptr<Node>>, v: u32 }
 fn main() -> unit {
    match try_allocate_one<Node>() { None => { unit }, Some(b1) => {
      let OneBacking { allocation, raw } = b1; let al = allocation; let sl = into_slot<Node>(raw);
      let life = lifetime_domain();
      let p = loan_read(life) { |s| initialize(sl, Node { next: Option<ptr<Node>>::None, v: u32(1) }, s) };

      let k = loop (cur = p, i = u32(0)) { if (i < u32(3)) { continue(cur, i + u32(1)); } else { break i; } };
      let vac = loan_exclusive_read(life) { |e| destroy(p, e) };
      let full = erase_slot<Node>(vac); finalize_domain(life); deallocate(al, full); unit } }
 }
