struct C { v: u8 }
fn t() -> u8 { match try_allocate_one<C>() { None => { u8(0) }, Some(g) => {
  let OneBacking { allocation, raw } = g; let a1 = allocation; let e = into_slot<C>(raw); let life = lifetime_domain();
  let p = loan_read(life) { |s| initialize(e, C { v: u8(7) }, s) };
  let seen = loan_read(life) { |s|
    match try_allocate_one<C>() {
      None => { let c = read(ref_from_ptr(read, p, s)); c@v },
      Some(h) => { let OneBacking { allocation, raw } = h; let e2 = into_slot<C>(raw); let life2 = lifetime_domain(); let p2 = loan_read(life2) { |s2| initialize(e2, C { v: u8(7) }, s2) };
   let r2 = loan_read(life2) { |s2| let a = read(ref_from_ptr(read, p, s)); let b = replace(ref_from_ptr(write, p2, s2), a); b@v };
   let x2 = loan_exclusive_read(life2) { |k| destroy(p2, k) }; let f2 = erase_slot<C>(x2); finalize_domain(life2); deallocate(allocation, f2); r2 },
    } };
  let x = loan_exclusive_read(life) { |k| destroy(p, k) }; let f = erase_slot<C>(x); finalize_domain(life); deallocate(a1, f); seen } } }
fn main() -> unit { let x = t(); assert(x == u8(7)); unit }
