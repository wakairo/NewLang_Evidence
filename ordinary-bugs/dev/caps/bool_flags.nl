struct Opts { a: bool, b: bool }
fn width(o: ref<read,Opts>) -> u32 { if (read(o@a)) { u32(9) } else { u32(0) } }
fn main() -> unit { let o = Opts { a: true, b: false }; let w = loan_read(o) { |r| width(r) }; assert(w == u32(9)); unit }
