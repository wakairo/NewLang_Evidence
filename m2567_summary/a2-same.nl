fn same(x: u32) -> u32 { x }
export(c) fn top(d: u32) -> u32 { if (d == u32(0)) { u32(0) } else { u32(100) / same(d) } }
