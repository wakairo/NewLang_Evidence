fn half(x: u32) -> u32 { x / u32(2) }
export(c) fn top(x: u32) -> u32 { if (x < u32(10)) { half(x) + u32(4294967290) } else { u32(0) } }
