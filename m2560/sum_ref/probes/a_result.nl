fn f(e: ref<read,Result<u8,u32>>) -> u8 { match e { Ok(v) => { read(v) }, Err(k) => { u8(0) }, } } fn main() -> unit { let a = Result<u8,u32>::Ok(u8(1)); let x = loan_read(a) { |w| f(w) }; unit }
