struct P { at: usize, bad: bool }
fn expr(s: span<read,u8>, p: ref<write,P>, depth: usize) -> u32 { let a = term(s, p, depth); let i = read(p@at);
 if (i < len(s)) { if (read(element(s,i)) == u8(43)) { store(p@at, i + usize(1)); let b = expr(s, p, depth); if (a < u32(10000)) { if (b < u32(10000)) { a + b } else { u32(0) } } else { u32(0) } } else { a } } else { a } }
fn term(s: span<read,u8>, p: ref<write,P>, depth: usize) -> u32 { let i = read(p@at);
 if (i < len(s)) { let c = read(element(s,i)); store(p@at, i + usize(1));
  if (c == u8(40)) { if (depth == usize(0)) { store(p@bad, true); return u32(0); } else { unit }; let v = expr(s, p, depth - usize(1)); let j = read(p@at); if (j < len(s)) { store(p@at, j + usize(1)); } else { store(p@bad, true); }; v }
  else { if (c >= u8(48)) { u32(c - u8(48)) } else { store(p@bad, true); u32(0) } } } else { store(p@bad, true); u32(0) } }
fn main() -> unit { let d = Array<u8,7>{u8(40),u8(49),u8(43),u8(50),u8(41),u8(43),u8(51)}; let p = P{at:usize(0),bad:false};
 let r = loan_read(d) { |s| loan_write(p) { |q| expr(array_span(s), q, usize(10)) } }; assert(r == u32(6)); assert(!p@bad); unit }
