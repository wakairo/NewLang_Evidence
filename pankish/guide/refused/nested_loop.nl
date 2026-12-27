// P14-LOOP-NESTED
fn z(n: usize) -> usize { loop (i = usize(0)) { if (i >= n) { return i; } else { unit }; let k = loop (j = usize(0)) { if (j >= n) { break j; } else { unit }; continue(j + usize(1)); }; continue(i + usize(1)); } }
