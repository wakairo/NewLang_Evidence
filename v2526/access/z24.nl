extern(c) type gz_state;
unchecked extern(c) fn gz_fd(s: ref<read,gz_state>) -> i32;
unchecked extern(c) fn gz_set_again(s: ref<write,gz_state>, v: i32) -> unit;
unchecked extern(c) fn gz_set_eof(s: ref<write,gz_state>, v: i32) -> unit;
unchecked extern(c) fn read(fd: i32, to: span<write,u8>) -> i64;
unchecked extern(c) fn clear_errno() -> unit;
unchecked extern(c) fn errno_is_again() -> bool;
unchecked extern(c) fn gz_error_errno(s: ref<write,gz_state>) -> unit;

struct Last { ret: i64, some: bool }
export(c) fn gz_load(nonnull state: ref<write,gz_state>, nonnull buf: span<write,u8>, nonnull have: ref<write,u32>) -> i32 {
    let n = len(buf);
    assert(n <= usize(4294967295));
    let max = usize(1073741824);
    gz_set_again(state, i32(0));
    clear_errno();
    store(have, u32(0));
    let Last { ret, some } = loop (h = usize(0)) {
        if (h <= n) {
            let left = n - h;
            let get = if (left > max) { max } else { left };
            let r = read(gz_fd(state), subspan(buf, h, get));
            if (r > i64(0)) {
                let got = usize(r);
                assert(got <= get);
                let now = h + got;
                assert(now <= usize(4294967295));
                store(have, u32(now));
                if (now < n) { continue(now); } else { break Last { ret: r, some: true }; }
            } else { break Last { ret: r, some: h > usize(0) }; }
        } else { break Last { ret: i64(0), some: true }; }
    };
    if (ret < i64(0)) {
        if (errno_is_again()) {
            gz_set_again(state, i32(1));
            if (some) { return i32(0); } else { unit }
        } else { unit };
        gz_error_errno(state);
        return i32(-1);
    } else { unit };
    if (ret == i64(0)) { gz_set_eof(state, i32(1)) } else { unit };
    i32(0)
}
