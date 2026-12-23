. ./t.sh
H='sum Way { A, B(u8) } fn main() -> unit { let n = usize(1); let p = u8(3); let q = u8(9); let o = Way::A; '
t x1 "$H loan_write(p) { |a| loan_write(q) { |b| match o { A => { store(a, u8(1)) }, B(v) => { store(a, u8(1)) }, } } }; unit }"
t x2 "$H loan_write(p) { |a| match o { A => { store(a, u8(1)) }, B(v) => { store(a, u8(1)) }, } }; unit }"
t x3 "$H match o { A => { loan_write(p) { |a| store(a, u8(1)) } }, B(v) => { loan_write(p) { |a| store(a, u8(1)) } }, }; unit }"
t x4 "$H loan_write(p) { |a| let o2 = o; match o2 { A => { store(a, u8(1)) }, B(v) => { store(a, u8(1)) }, }; unit }; unit }"
t x5 "$H loan_write(p) { |a| loan_write(q) { |b| let u = match o { A => { let old = replace(a, read(b)); store(b, old) }, B(v) => { store(a, u8(1)) }, }; u } }; unit }"
t x6 "$H loan_write(p) { |a| loan_write(q) { |b| match o { A => { swap(a, b) }, B(v) => { swap(a, b) }, } } }; unit }"
t x7 "$H loan_write(p) { |a| loan_write(q) { |b| if (n < usize(9)) { let old = replace(a, read(b)); store(b, old) } else { store(a, u8(1)) } } }; unit }"
