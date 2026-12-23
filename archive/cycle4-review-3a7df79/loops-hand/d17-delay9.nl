sum S { A, B(u8) }
struct P { a: u8, b: u8 }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v) }
fn bump(r: ref<write,u8>, v: u8) -> unit { store(r, v) }
fn f(x: u8, k: usize) -> u8 { let v0 = u8(1); let v1 = u8(1); let v2 = u8(1); let v3 = u8(1); let v4 = u8(1); let v5 = u8(1); let v6 = u8(1); let v7 = u8(1); let v8 = u8(1); let v9 = u8(1); loop (i = usize(0)) { if (i < k) { let z = u8(9) / v0; let t1 = v1; let t2 = v2; let t3 = v3; let t4 = v4; let t5 = v5; let t6 = v6; let t7 = v7; let t8 = v8; let t9 = v9; loan_write(v0) { |r| store(r, t1) };loan_write(v1) { |r| store(r, t2) };loan_write(v2) { |r| store(r, t3) };loan_write(v3) { |r| store(r, t4) };loan_write(v4) { |r| store(r, t5) };loan_write(v5) { |r| store(r, t6) };loan_write(v6) { |r| store(r, t7) };loan_write(v7) { |r| store(r, t8) };loan_write(v8) { |r| store(r, t9) };loan_write(v9) { |r| store(r, x) }; continue(i + usize(1)); } else { break unit; } }; u8(1) }
fn main() -> unit { unit }
