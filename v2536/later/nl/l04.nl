// sqlite3_db_config。3つの版で同じ。戻りがfalseなら、知らない番号
// ビットの演算が無いので、割り算と余りで1ビットずつ変える（mは2のべき）
fn put(old: u64, m: u64, on: bool) -> u64 {
    assert(m > u64(0));
    let q = old / m;
    let r = q % u64(2);
    let has = r == u64(1);
    if (has) { if (on) { return old; } else { unit } } else { if (on) { unit } else { return old; } };
    if (on) { assert(old <= u64(9223372036854775807)); assert(m <= u64(9223372036854775807)); old + m } else { assert(old >= m); old - m }
}
export(c) fn next_flags(op: u32, onoff: i32, nonnull flags: span<write,u64>) -> bool {
    let size = len(flags);
    assert(size >= usize(1));
    if (op < u32(1002)) { return false; } else { unit };
    if (op > u32(1022)) { return false; } else { unit };
    let i = usize(op - u32(1002));
    let masks = Array<u64,21>{u64(16384), u64(262144), u64(4194304), u64(65536), u64(2048), u64(8388608), u64(16777216), u64(33554432), u64(268435456), u64(134217729), u64(67108864), u64(1073741824), u64(536870912), u64(2147483648), u64(2), u64(128), u64(1024), u64(4096), u64(68719476736), u64(137438953472), u64(274877906944)};
    let m = loan_read(masks) { |t| read(element(array_span(t), i)) };
    let old = read(element(flags, usize(0)));
    if (onoff >= i32(0)) {
        let on = onoff > i32(0);
        if (m == u64(134217729)) { store(element(flags, usize(0)), put(put(old, u64(1), on), u64(134217728), on)) }
        else { store(element(flags, usize(0)), put(old, m, on)) }
    } else { unit };
    true
}
