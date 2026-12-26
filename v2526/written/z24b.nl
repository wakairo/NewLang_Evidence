struct Gz { fd: i32, again: bool, eof: bool }
fn rd(fd: i32, b: span<write,u8>) -> i32 { let n = len(b); if (n > usize(3)) { i32(3) } else { i32(n) } }
fn err() -> i32 { i32(11) }
fn gz_error(s: ref<write,Gz>, code: i32) -> unit { unit }
fn gz_load(state: ref<write,Gz>, buf: span<write,u8>, have: ref<write,u32>) -> i32 {
    let max = u32(1073741824);
    let n = len(buf);
    assert(n <= usize(4294967295));
    store(state@again, false);
    store(have, u32(0));
    let ret = loop (h = usize(0)) {
        let left = n - h;
        let get = if (left > usize(max)) { usize(max) } else { left };
        let r = rd(read(state@fd), subspan(buf, h, get));
        if (r <= i32(0)) { break r; } else { unit };
        let got = usize(r);
        assert(got <= get);
        let now = h + got;
        assert(now <= usize(4294967295));
        store(have, u32(now));
        if (now < n) { continue(now); } else { break r; }
    };
    if (ret < i32(0)) {
        if (err() == i32(11)) {
            store(state@again, true);
            if (read(have) == u32(0)) { unit } else { return i32(0); };
        } else { unit };
        gz_error(state, i32(-1));
        return i32(-1);
    } else { unit };
    if (ret == i32(0)) { store(state@eof, true) } else { unit };
    i32(0)
}
fn main() -> unit {
    let g = Gz { fd: i32(0), again: true, eof: false }; let b = Array<u8,7>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)}; let h = u32(9);
    let r = loan_write(g) { |x| loan_write(b) { |y| loan_write(h) { |z| gz_load(x, array_span(y), z) } } };
    assert(r == i32(0)); assert(h == u32(7)); unit
}
