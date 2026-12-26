// 代役：c_read（read）、clear_errno・is_again・error_text（薄いC）、gz_error（Pankの呼び先）。any は、検査が知らない結果の元
struct Gz { fd: i32, again: bool, eof: bool, err: i32 }
struct Any { got: i64, again: bool, text: usize }
fn c_read(fd: i32, b: span<write,u8>, any: ref<read,Any>) -> i64 { read(any@got) }
fn clear_errno() -> unit { unit }
fn is_again(any: ref<read,Any>) -> bool { read(any@again) }
fn error_text(to: span<write,u8>, any: ref<read,Any>) -> usize { read(any@text) }
fn gz_error(s: ref<write,Gz>, code: i32, text: span<read,u8>) -> unit { store(s@err, code) }
fn fail(state: ref<write,Gz>, any: ref<read,Any>) -> unit {
    let text = Array<u8,8>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let n = loan_write(text) { |t| error_text(array_span(t), any) };
    assert(n <= usize(8));
    loan_read(text) { |t| gz_error(state, i32(-1), subspan(array_span(t), usize(0), n)) }
}
fn gz_load(state: ref<write,Gz>, buf: span<write,u8>, have: ref<write,u32>, any: ref<read,Any>) -> i32 {
    let max = usize(1073741824);
    let n = len(buf);
    assert(n <= usize(4294967295));
    store(state@again, false);
    clear_errno();
    store(have, u32(0));
    let ret = loop (h = usize(0)) {
        let left = n - h;
        let get = if (left > max) { max } else { left };
        let r = c_read(read(state@fd), subspan(buf, h, get), any);
        if (r <= i64(0)) { break r; } else { unit };
        assert(r > i64(0));
        let got = usize(r);
        assert(got <= get);
        let now = h + got;
        assert(now <= usize(4294967295));
        store(have, u32(now));
        if (now < n) { continue(now); } else { break r; }
    };
    if (ret < i64(0)) {
        if (is_again(any)) {
            store(state@again, true);
            if (read(have) == u32(0)) { unit } else { return i32(0); };
        } else { unit };
        fail(state, any);
        return i32(-1);
    } else { unit };
    if (ret == i64(0)) { store(state@eof, true) } else { unit };
    i32(0)
}
fn main() -> unit {
    let g = Gz { fd: i32(0), again: true, eof: false, err: i32(0) }; let b = Array<u8,7>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)}; let h = u32(9);
    let a = Any { got: i64(7), again: false, text: usize(3) };
    let r = loan_write(g) { |x| loan_write(b) { |y| loan_write(h) { |z| loan_read(a) { |w| gz_load(x, array_span(y), z, w) } } } };
    assert(r == i32(0)); assert(h == u32(7));
    let e = Any { got: i64(-1), again: false, text: usize(3) };
    let q = loan_write(g) { |x| loan_write(b) { |y| loan_write(h) { |z| loan_read(e) { |w| gz_load(x, array_span(y), z, w) } } } };
    assert(q == i32(-1)); assert(h == u32(0)); unit
}
