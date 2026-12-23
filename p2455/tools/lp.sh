. ./t.sh
R='struct Node { next: Option<ptr<Node>>, payload: u8 } '
B='let m = Node { next: Option<ptr<Node>>::None, payload: u8(22) }; let pm = loan_read(m) { |r| ptr_from_ref(r) }; let l = Node { next: Option<ptr<Node>>::Some(pm), payload: u8(11) };'
t p1 "$R fn main() -> unit { $B let n = loop (i = usize(0), s = u8(0)) { if (i < usize(3)) { continue(i + usize(1), s + u8(1)); } else { break s; } }; assert(n == u8(3)); unit }"
t p2 "$R fn main() -> unit { $B let c = u8(0); loop (i = usize(0)) { if (i < usize(3)) { loan_write(c) { |w| store(w, u8(9)) }; continue(i + usize(1)); } else { break unit; } }; assert(c == u8(9)); unit }"
t p3 "$R fn main() -> unit { $B loop (i = usize(0)) { if (i < usize(3)) { loan_write(l@next) { |w| store(w, Option<ptr<Node>>::None) }; continue(i + usize(1)); } else { break unit; } }; unit }"
t p4 "$R fn main() -> unit { $B loop (i = usize(0)) { if (i < usize(3)) { let k = l@payload; assert(k == u8(11)); continue(i + usize(1)); } else { break unit; } }; unit }"
t p5 "$R fn main() -> unit { $B loop (i = usize(0)) { if (i < usize(3)) { let k = l@next; match k { None => { unit }, Some(q) => { let v = loan_read_ptr(q) { |r| read(r@payload) }; assert(v == u8(22)) }, }; continue(i + usize(1)); } else { break unit; } }; unit }"
t p6 "$R fn main() -> unit { $B loop (i = usize(0)) { if (i < usize(3)) { loan_write(l@payload) { |w| store(w, u8(1)) }; continue(i + usize(1)); } else { break unit; } }; unit }"
t p7 "$R fn main() -> unit { $B loop (i = usize(0)) { break unit; }; unit }"
t p8 "$R fn main() -> unit { $B let d = u8(1); loop (i = usize(0)) { if (i < usize(3)) { let z = u8(9) / d; loan_write(d) { |w| store(w, u8(0)) }; continue(i + usize(1)); } else { break unit; } }; unit }"
t p9 "$R fn main() -> unit { $B unit }"
