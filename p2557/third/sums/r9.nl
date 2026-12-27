sum Slot { Free, Tomb, Used(u32) }
fn find(t: Array<Slot,8>, k: u32) -> Option<usize> { let start = usize(3); loan_read(t) { |r| loop (n = usize(0), i = start) {
  if (n >= usize(8)) { break Option<usize>::None; } else { unit };
  if (i >= usize(8)) { break Option<usize>::None; } else { unit };
  match element(array_span(r), i) { Free => { break Option<usize>::None; }, Tomb => { unit }, Used(u) => { if (read(u) == k) { break Option<usize>::Some(i); } else { unit } } };
  let next = if (i == usize(7)) { usize(0) } else { i + usize(1) };
  continue(n + usize(1), next); } } }
fn insert(t0: Array<Slot,8>, k: u32) -> Array<Slot,8> { let t = t0; loan_write(t) { |w| loop (i = usize(0)) {
  if (i >= usize(8)) { break unit; } else { unit };
  let s = read(element(array_span(w), i));
  match s { Free => { store(element(array_span(w), i), Slot::Used(k)); break unit; }, Tomb => { store(element(array_span(w), i), Slot::Used(k)); break unit; }, Used(u) => { unit } };
  continue(i + usize(1)); } }; t }
fn main() -> unit { let e = Slot::Free; let t = Array<Slot,8>{e, e, Slot::Tomb, e, e, e, e, e}; let a = insert(t, u32(5)); let b = insert(a, u32(6)); let c = insert(b, u32(7)); let d = insert(c, u32(8));
  let f = find(d, u32(8)); match f { Some(i) => { assert(i == usize(3)); }, None => { assert(false); } }; let g = find(d, u32(99)); match g { Some(i) => { assert(false); }, None => { unit } }; }
