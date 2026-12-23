fn main() -> unit { let work = Array<u8,1>{u8(1)}; loan_write(work) { |w| let s = array_span(w);
 let old = replace(element(s, usize(0)), u8(3)); let c = old == u8(2) && read(element(s, usize(0))) == u8(3); unit }; unit }
