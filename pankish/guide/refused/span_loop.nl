// P14-LOOP-CARRY
fn z(s: span<read,u8>) -> usize { loop (t = s) { if (len(t) == usize(0)) { return usize(0); } else { unit }; continue(subspan(t, usize(1), len(t) - usize(1))); } }
