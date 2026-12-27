sum Token { End, Num(u32), Op(u8), }
fn add(ts: Array<Token,4>) -> u32 {
    loan_read(ts) { |r|
        let s = array_span(r);
        loop (i = usize(0), t = u32(0)) {
            if (i >= len(s)) { break t; } else { unit };
            let n = match element(s, i) { End => { u32(0) }, Num(v) => { read(v) }, Op(o) => { u32(1) } };
            if (t > u32(1000) || n > u32(1000)) { break t; } else { unit };
            continue(i + usize(1), t + n);
        }
    }
}
fn main() -> unit { let t = add(Array<Token,4>{Token::Num(u32(3)), Token::Op(u8(43)), Token::Num(u32(4)), Token::End}); assert(t == u32(8)); }
