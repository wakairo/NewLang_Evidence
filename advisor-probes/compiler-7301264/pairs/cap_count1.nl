fn f(s: span<read,u8>) -> usize {    if (len(s) > usize(9223372036854775807)) { return usize(0); } else { unit };
 loop (i = usize(0), n = usize(1)) { if (i < len(s)) { if (read(element(s, i)) == u8(10)) { continue(i + usize(1), n + usize(1)); } else { continue(i + usize(1), n); } } else { break n; } } }
fn main() -> unit { unit }
