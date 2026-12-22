fn main() -> unit { let g = u8(3); let r = loop (i = usize(0)) { loan_read(g) { |ref| let o = if (i < usize(2)) { continue(i + usize(1)); } else { break read(ref); }; }; }; assert(r == u8(3)); unit }
