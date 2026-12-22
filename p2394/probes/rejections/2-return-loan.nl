sum S { A, B(u8), C }
fn main() -> unit { let s = S::B(u8(5)); loan_read(s) { |r| match r { A => { return unit; }, B(p) => { unit }, C => { unit }, } }; unit }
