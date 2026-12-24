struct Node { next: Option<ptr<Node>>, v: u32 }
 fn main() -> unit {
    match try_allocate_one<Node>() { None => { unit }, Some(b1) => {
      let OneBacking { allocation, raw } = b1; let al = allocation; let sl = into_slot<Node>(raw);
      let life = lifetime_domain();
      let p = loan_read(life) { |s| initialize(sl, Node { next: Option<ptr<Node>>::None, v: u32(1) }, s) };

      loan_read(life) { |s|
        let first = Option<ptr<Node>>::Some(p);
        loop (cur = first) { match cur { None => { break unit; }, Some(q) => {
            let r = ref_from_ptr(read, q, s); let n = read(r@next); continue(n); } } } };
      let vac = loan_exclusive_read(life) { |e| destroy(p, e) };
      let full = erase_slot<Node>(vac); finalize_domain(life); deallocate(al, full); unit } }
 }
