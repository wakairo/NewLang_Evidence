fn main() -> unit { let a = Option<u8>::Some(u8(3)); let x = loan_read(a) { |r| match r { None => { u8(0) }, Some(v) => { read(v) }, } }; unit }
