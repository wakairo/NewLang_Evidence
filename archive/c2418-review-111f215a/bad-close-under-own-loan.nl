struct C { v: u8 }
fn t() -> u8 { match try_allocate_one<C>() { None => { u8(0) }, Some(g) => {
  let OneBacking { allocation, raw } = g; let a1 = allocation; let e = into_slot<C>(raw); let life = lifetime_domain();
  let p = loan_read(life) { |s| initialize(e, C { v: u8(7) }, s) };
  let seen = loan_read(life) { |s|
    match try_allocate_one<C>() {
      None => { let x = loan_exclusive_read(life) { |k| destroy(p, k) }; let f = erase_slot<C>(x); finalize_domain(life); deallocate(a1, f); u8(7) },
      Some(h) => { let OneBacking { allocation, raw } = h; deallocate(allocation, raw); let x = loan_exclusive_read(life) { |k| destroy(p, k) }; let f = erase_slot<C>(x); finalize_domain(life); deallocate(a1, f); u8(7) },
    } };
   seen } } }
fn main() -> unit { let x = t(); assert(x == u8(7)); unit }
