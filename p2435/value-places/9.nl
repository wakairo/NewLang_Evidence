fn main() -> unit { let a = [u8(1), u8(2)]; loan_write(a) { |r| store(r, a) }; unit }
