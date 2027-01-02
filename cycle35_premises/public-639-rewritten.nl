fn coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g;
   deallocate(allocation, raw);
   true }, } }
struct River { jade: Option<ptr<River>>, north: Option<ptr<River>>, umber: u32 }
fn get25(s: ref<read,LifetimeDomain>, a0: ptr<River>) -> Option<ptr<River>> { let r = ref_from_ptr(read, a0, s);
 read(r@north) }
fn folw31(s: ref<read,LifetimeDomain>, a0: Option<ptr<River>>) -> unit { folw30(a0, s) }
fn main() -> unit { let v0 = coin();
 let v1 = if (coin()) { u32(9) } else { u32(12) };
 let v2 = if (coin()) { usize(2) } else { usize(0) };
 run(v0, v1, v2) }
fn get26(a0: ptr<River>, s: ref<read,LifetimeDomain>) -> Option<ptr<River>> { get25(s, a0) }
fn rd20(s: ref<read,LifetimeDomain>, a0: ptr<River>) -> u32 { let r = ref_from_ptr(read, a0, s);
 return read(r@umber);
}
fn selp17(a0: bool, a1: ptr<River>, a2: ptr<River>) -> ptr<River> { if (a0) { a1 } else { a2 } }
fn selp18(a2: ptr<River>, a1: ptr<River>, a0: bool) -> ptr<River> { selp17(a0, a1, a2) }
fn folw30(a0: Option<ptr<River>>, s: ref<read,LifetimeDomain>) -> unit { match a0 { None => { unit }, Some(t) => { assert(false); unit }, } }
fn run(c4: bool, c6: u32, n22: usize) -> unit { let d9 = lifetime_domain();
 let g8 = match try_allocate_one<River>() { None => { finalize_domain(d9);
   return unit;
  }, Some(x10) => { x10 }, };
 let OneBacking { allocation, raw } = g8;
 let al_a1 = allocation;
 let sl_a1 = into_slot<River>(raw);
 let a1 = loan_read(d9) { |s11| initialize(sl_a1, River { jade: Option<ptr<River>>::None, north: Option<ptr<River>>::None, umber: u32(11) }, s11) };
 match try_allocate_one<River>() { None => { let e13 = loan_exclusive_read(d9) { |z14| destroy(a1, z14) };
   deallocate(al_a1, erase_slot<River>(e13));
   finalize_domain(d9);
   unit }, Some(g12) => { let OneBacking { allocation, raw } = g12;
   let al_a2 = allocation;
   let sl_a2 = into_slot<River>(raw);
   let a2 = loan_read(d9) { |s15| initialize(sl_a2, River { jade: Option<ptr<River>>::None, north: Option<ptr<River>>::None, umber: u32(16) }, s15) };
   let q3 = selp18(a2, a1, c4);
   let v21 = loan_read(d9) { |s19| rd20(s19, a1) };
   assert(v21 == u32(11));
   loop (i23 = usize(0)) { if (i23 < n22) { if (c6 == u32(9)) { let o7 = loan_read(d9) { |s24| get26(q3, s24) };
      loan_read(d9) { |s27| folset28(o7, Option<ptr<River>>::Some(a2), s27) };
      loan_read(d9) { |s29| folw31(s29, o7) };
      unit } else { unit };
     continue(i23 + usize(1));
    } else { break unit;
   } };
   let e32 = loan_exclusive_read(d9) { |z33| destroy(a1, z33) };
   deallocate(al_a1, erase_slot<River>(e32));
   let e34 = loan_exclusive_read(d9) { |z35| destroy(a2, z35) };
   deallocate(al_a2, erase_slot<River>(e34));
   finalize_domain(d9);
   unit }, } }
fn folset28(a0: Option<ptr<River>>, a1: Option<ptr<River>>, s: ref<read,LifetimeDomain>) -> unit { match a0 { None => { unit }, Some(k) => { assert(false); unit }, } }
