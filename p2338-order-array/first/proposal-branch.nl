// INTEGER-ARITHMETIC-PRECISION（i < u32(10) に替えると通る）
fn f(i: u32, n: u32) -> u32 { if (i < n) { i + u32(1) } else { i } }
