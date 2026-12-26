// xDel の種類: 0 無し(STATIC), 1 TRANSIENT, 2 DYNAMIC, 3 関数。結果: 0 大きすぎる, 1 大きすぎる(DbFree), 2 大きすぎる(xDelを呼ぶ), 3 写す, 4 DYNAMICを受け取る, 5 STATIC, 6 xDelつき
export(c) fn text_plan(size: i64, ends: bool, limit: i64, kind: u8, nonnull flags: ref<write,u16>) -> u8 {
    let f = if (ends) { u16(514) } else { u16(2) };
    store(flags, f);
    if (size > limit) {
        if (kind == u8(2)) { return u8(1); } else { unit };
        if (kind == u8(3)) { return u8(2); } else { unit };
        return u8(0);
    } else { unit };
    if (kind == u8(1)) { return u8(3); } else { unit };
    if (kind == u8(0)) { store(flags, f + u16(8192)); return u8(5); } else { unit };
    store(flags, f + u16(4096));
    if (kind == u8(2)) { u8(4) } else { u8(6) }
}
