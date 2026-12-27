sum Token { End, Num(u32), Op(u8), }
fn value(t: ref<read,Token>) -> u32 { match t { End => { u32(0) }, Num(v) => { read(v) }, Op(o) => { u32(1) } } }
fn add(ts: Array<Token,4>, i: usize) -> u32 {
    if (i >= usize(4)) { return u32(0); } else { unit };
    loan_read(ts) { |r| value(element(array_span(r), i)) }
}
fn add2(ts: Array<Token,4>, i: usize) -> u32 {
    if (i >= usize(4)) { return u32(0); } else { unit };
    loan_read(ts) { |r| let t = read(element(array_span(r), i)); match t { End => { u32(0) }, Num(v) => { v }, Op(o) => { u32(1) } } }
}
fn main() -> unit { let t = add(Array<Token,4>{Token::Num(u32(3)), Token::Op(u8(43)), Token::Num(u32(4)), Token::End}, usize(2)); assert(t == u32(4)); }
