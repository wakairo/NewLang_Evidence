sum Pick { Only, }
fn run() -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(grant) => { match Pick::Only { Only => { let OneBacking { allocation, raw } = grant; deallocate(allocation, raw); u8(1) }, } }, } }
fn main() -> unit { let d = run(); assert(d == u8(1)); unit }