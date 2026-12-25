fn sieve(s: span<write,bool>) -> unit { loop (p = usize(2)) { if (p < len(s)) { if (p > usize(1000)) { return unit; } else { unit }; let q = p * p; loop (i = q) { if (i < len(s)) { return unit; store(element(s, i), true); if (i > usize(1000000)) { break unit; } else { unit }; continue(i + p); } else { break unit; } }; continue(p + usize(1)); } else { return unit; } } }
fn main() -> unit {
let b = match try_heap_array<bool>(usize(30)) { None => { return unit; }, Some(g) => { g }, };
loan_write(b) { |q| sieve(array_span(q)) }; let v = loan_read(b) { |r| read(element(array_span(r), usize(27))) }; assert(v); release_heap(b);
 unit }

// error(cli)[V1-BACKEND-UNSUPPORTED]: accepted program uses a construct outside the V0/V1 Checked-C spine
// note: /tmp/tmpac_3cwzr/a.nl
// 