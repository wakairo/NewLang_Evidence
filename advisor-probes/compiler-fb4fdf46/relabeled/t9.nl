export(c) fn f(nonnull a: ref<read,Array<u8,8>>, off: usize, n: usize) -> m32 {
 let s = array_span(a);
 loop (i = usize(0), k = usize(0)) { if (i < usize(8)) { if (read(element(s, i)) == u8(3)) { if (k < usize(9)) { let v = read(element(s, k)); continue(i + usize(1), k + usize(1)); } else { break m32(9); } } else { continue(i + usize(1), k); } } else { break m32(1); } }
}
