sum H { Ok(usize), Bad, }
fn hdr(a: ref<read,Array<u8,8>>) -> H { let n = usize(read(element(array_span(a), usize(0)))); if (n < usize(8)) { H::Ok(n) } else { H::Bad } }
fn last(a: ref<read,Array<u8,8>>) -> u8 { match hdr(a) { Ok(n) => { read(element(array_span(a), n)) }, Bad => { u8(0) }, } }
fn main() -> unit { let a = Array<u8,8>{u8(3),u8(2),u8(3),u8(44),u8(5),u8(6),u8(7),u8(8)}; let z = loan_read(a) { |r| last(r) }; assert(z == u8(44)); unit }
