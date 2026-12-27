struct Node { left: usize, right: usize, value: m64 }
fn total(t: span<read,Node>, i: usize) -> m64 {
 if (i < len(t)) { let n = element(t, i); let l = total(t, read(n@left)); let r = total(t, read(n@right)); l + r + read(n@value) } else { m64(0) } }
fn build(t: span<write,Node>) -> unit { loop (i = usize(0)) { if (i < len(t)) { if (i < usize(100000000)) { store(element(t,i), Node{left: i * usize(2) + usize(1), right: i * usize(2) + usize(2), value: m64(1)}); } else { unit }; continue(i + usize(1)); } else { return unit; } } }
fn rep(t: span<read,Node>, k: usize) -> unit { loop (i = usize(0)) { if (i < k) { let r = total(t, usize(0)); assert(r == m64(16383)); continue(i + usize(1)); } else { return unit; } } }
fn main() -> unit { match try_heap_array<Node>(usize(16383)) { None => { unit }, Some(h) => { loan_write(h) { |p| build(array_span(p)) }; loan_read(h) { |p| rep(array_span(p), usize(5000)) }; release_heap(h); unit }, }; unit }
