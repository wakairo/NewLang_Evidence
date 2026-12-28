fn down(n: u64) -> u64 { if (n == u64(0)) { u64(0) } else { let a = Array<u64,8>{n, n, n, n, n, n, n, n}; let k = down(n - u64(1)); let v = loan_read(a) { |r| read(element(array_span(r), usize(1))) }; if (k == u64(7)) { v } else { u64(7) } } }
export(c) fn go(n: u64) -> u64 { down(n) }
