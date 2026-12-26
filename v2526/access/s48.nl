extern(c) type Wal;
unchecked extern(c) fn wal_read_lock(s: ref<read,Wal>) -> i16;
unchecked extern(c) fn wal_write_lock(s: ref<read,Wal>) -> u8;
unchecked extern(c) fn wal_set_write_lock(s: ref<write,Wal>, v: u8) -> unit;
unchecked extern(c) fn wal_enable_blocking(w: ref<write,Wal>) -> i32;
unchecked extern(c) fn wal_disable_blocking(w: ref<write,Wal>) -> unit;
unchecked extern(c) fn walLockExclusive(w: ref<write,Wal>, idx: i32, n: i32) -> i32;
unchecked extern(c) fn walUnlockExclusive(w: ref<write,Wal>, idx: i32, n: i32) -> unit;

export(c) fn sqlite3WalWriteLock(nonnull w: ref<write,Wal>, on: i32) -> i32 {
    let held = wal_read_lock(w);
    assert(held < i16(0) || on == i32(0));
    if (on != i32(0)) {
        if (wal_enable_blocking(w) != i32(0)) {
            let rc = walLockExclusive(w, i32(0), i32(1));
            if (rc == i32(0)) { wal_set_write_lock(w, u8(1)) } else { unit };
            wal_disable_blocking(w);
            rc
        } else { i32(0) }
    } else {
        if (wal_write_lock(w) != u8(0)) {
            walUnlockExclusive(w, i32(0), i32(1));
            wal_set_write_lock(w, u8(0))
        } else { unit };
        i32(0)
    }
}
