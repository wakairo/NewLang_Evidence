// P11-RECURSIVE-ANALYSIS-PRECISION
fn z(n: usize) -> usize { if (n == usize(0)) { n } else { z(n - usize(1)) } }
