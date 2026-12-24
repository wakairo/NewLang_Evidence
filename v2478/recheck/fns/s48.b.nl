struct Wal { read_lock: i32, write_lock: bool, has_db: bool, locked: bool }
fn enable_blocking(w: ref<write,Wal>) -> bool { read(w@has_db) }
fn disable_blocking(w: ref<write,Wal>) -> unit { unit }
fn lock_exclusive(w: ref<write,Wal>, idx: i32, n: i32) -> i32 { store(w@locked, true); i32(0) }
fn unlock_exclusive(w: ref<write,Wal>, idx: i32, n: i32) -> unit { store(w@locked, false) }
fn wal_write_lock(w: ref<write,Wal>, lock: bool) -> i32 {
    if (lock) {
        if (enable_blocking(w)) {
            let rc = lock_exclusive(w, i32(0), i32(1));
            if (rc == i32(0)) { store(w@write_lock, true) } else { unit };
            disable_blocking(w);
            rc
        } else { i32(0) }
    } else {
        if (read(w@write_lock)) {
            unlock_exclusive(w, i32(0), i32(1));
            store(w@write_lock, false)
        } else { unit };
        i32(0)
    }
}
fn main() -> unit {
    let v = Wal { read_lock: i32(-1), write_lock: false, has_db: true, locked: false };
    let a = loan_write(v) { |w| wal_write_lock(w, true) };
    assert(a == i32(0));
    let l = v@locked;
    let k = v@write_lock;
    assert(l);
    assert(k);
    let b = loan_write(v) { |w| wal_write_lock(w, false) };
    let m = v@locked;
    if (m) { assert(false) } else { unit };
    unit
}
