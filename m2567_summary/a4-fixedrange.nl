fn digit(x: u32) -> u32 { x % u32(10) }
export(c) fn top(x: u32) -> u32 { digit(x) + u32(4294967280) }
