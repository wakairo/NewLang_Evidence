fn swap2(a: span<write,u8>, i: usize, j: usize) -> unit { if (i < len(a)) { if (j < len(a)) { let x = read(element(a,i)); store(element(a,i), read(element(a,j))); store(element(a,j), x); } else { unit } } else { unit } }
fn part(a: span<write,u8>) -> usize { let n = len(a); if (n == usize(0)) { return usize(0); } else { unit }; let p = read(element(a, usize(0)));
 loop (i = usize(1), k = usize(0)) { if (i < n) { if (read(element(a,i)) < p) { if (k + usize(1) < n) { swap2(a, i, k + usize(1)); continue(i + usize(1), k + usize(1)); } else { continue(i + usize(1), k); } } else { continue(i + usize(1), k); } } else { swap2(a, usize(0), k); return k; } } }
fn sort(a: span<write,u8>) -> unit { let n = len(a); if (n < usize(2)) { return unit; } else { unit };
 let k = part(a); if (k < n) { sort(subspan(a, usize(0), k)); sort(subspan(a, k + usize(1), n - k - usize(1))); } else { unit }; unit }
fn main() -> unit { let d = Array<u8,6>{u8(5),u8(2),u8(9),u8(1),u8(5),u8(0)}; loan_write(d) { |p| sort(array_span(p)) };
 let x = loan_read(d) { |p| read(element(array_span(p), usize(0))) }; assert(x == u8(0)); let y = loan_read(d) { |p| read(element(array_span(p), usize(5))) }; assert(y == u8(9)); let z = loan_read(d) { |p| read(element(array_span(p), usize(2))) }; assert(z == u8(2)); unit }
