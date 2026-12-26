// The four loops of lib/mbsalign.c that decode a string (util-linux b865051, candidate 269).
extern(c) type mbstate_t;
unchecked extern(c) fn mbrtowc(to: ref<write,i32>, from: span<read,u8>, state: ref<write,mbstate_t>) -> usize;
unchecked extern(c) fn mbs_restart(state: ref<write,mbstate_t>) -> unit;
unchecked extern(c) fn iswprint(c: u32) -> bool;
unchecked extern(c) fn wcwidth(c: i32) -> i32;
unchecked extern(c) fn iscntrl(c: i32) -> bool;
unchecked extern(c) fn isprint(c: i32) -> bool;

fn add(width: i64, n: i64) -> i64 {
    assert(width > i64(-1000000000000000));
    assert(width < i64(1000000000000000));
    assert(n >= i64(-1));
    assert(n < i64(1000000000000000));
    width + n
}
fn count(n: usize) -> i64 { assert(n < usize(1000000000000000)); i64(n) }
fn cells(c: i32) -> i64 {
    if (c < i32(0)) { return i64(0); } else { unit };
    let n = wcwidth(c);
    if (n < i32(0)) { i64(-1) } else { i64(n) }
}
// p[0] is a backslash and p[1] is an x
fn hex_mark(p: span<read,u8>) -> bool {
    if (len(p) < usize(2)) { return false; } else { unit };
    if (read(element(p, usize(0))) != u8(92)) { return false; } else { unit };
    read(element(p, usize(1))) == u8(120)
}
fn digit(n: u8) -> u8 {
    if (n < u8(10)) { return u8(48) + n; } else { unit };
    if (n < u8(16)) { let d = n - u8(10); u8(97) + d } else { u8(48) }
}
fn put_hex(to: span<write,u8>, c: u8) -> unit {
    if (len(to) < usize(4)) { return unit; } else { unit };
    store(element(to, usize(0)), u8(92));
    store(element(to, usize(1)), u8(120));
    store(element(to, usize(2)), digit(c / u8(16)));
    store(element(to, usize(3)), digit(c % u8(16)));
}
// one of: 0 no escape, n the number of bytes of the escape sequence
fn ansi_escape(p: span<read,u8>) -> usize {
    let n = len(p);
    if (len(p) < usize(2)) { return usize(0); } else { unit };
    let c = read(element(p, usize(1)));
    if (c != u8(91)) {
        let one = c == u8(40) || c == u8(41) || c == u8(42) || c == u8(43);
        if (one) { return if (n > usize(2)) { usize(3) } else { usize(0) }; } else { return usize(0); };
    } else { unit };
    let middle = loop (i = usize(2)) {
        if (i < n) {
            let b = read(element(p, i));
            if (b < u8(48) || b > u8(63)) { break i; } else { continue(i + usize(1)); }
        } else { break i; }
    };
    let last = loop (i = middle) {
        if (i < n) {
            let b = read(element(p, i));
            if (b < u8(32) || b > u8(47)) { break i; } else { continue(i + usize(1)); }
        } else { break i; }
    };
    if (last >= n) { return usize(0); } else { unit };
    let b = read(element(p, last));
    if (b < u8(64) || b > u8(126)) { usize(0) } else { last + usize(1) }
}

// the number of bytes and the cells of one character; no bytes at the end of the string, cells -2 when it is not valid
struct Char { bytes: usize, cells: i64, printable: bool }
fn decode(p: span<read,u8>, state: ref<write,mbstate_t>) -> Char {
    let wc = i32(0);
    let used = loan_write(wc) { |w| mbrtowc(w, p, state) };
    if (used > len(p)) {
        mbs_restart(state);
        return Char { bytes: usize(1), cells: i64(-2), printable: false };
    } else { unit };
    Char { bytes: used, cells: cells(wc), printable: if (wc < i32(0)) { false } else { iswprint(u32(wc)) } }
}

export(c) fn mbs_nwidth_core(nonnull s: span<read,u8>, nonnull state: ref<write,mbstate_t>) -> i64 {
    let n = len(s);
    loop (at = usize(0), width = i64(0)) {
        if (at < n) {
            let left = n - at;
            let p = subspan(s, at, left);
            let c = read(element(s, at));
            if (c == u8(0)) { break width; } else { unit };
            if (c == u8(27)) {
                let skip = ansi_escape(p);
                if (skip == usize(0)) { continue(at + usize(1), width); } else { unit };
                if (skip <= left) { continue(at + skip, width); } else { break width; };
            } else { unit };
            if (iscntrl(i32(c))) { continue(at + usize(1), width); } else { unit };
            let Char { bytes, cells, printable } = decode(p, state);
            if (bytes == usize(0)) { break width; } else { unit };
            let more = if (printable && cells > i64(0)) { cells } else { i64(0) };
            if (bytes <= left) { continue(at + bytes, add(width, more)); } else { break width; };
        } else { break width; }
    }
}

// what one step does with the first bytes of the string: each byte as \x??, or a copy
struct Piece { take: usize, hex: bool, cells: i64 }
fn not_valid(c: u8) -> Piece {
    if (isprint(i32(c))) { Piece { take: usize(1), hex: false, cells: i64(1) } } else { Piece { take: usize(1), hex: true, cells: i64(4) } }
}
fn safe_piece(p: span<read,u8>, c: u8, state: ref<write,mbstate_t>) -> Piece {
    if (hex_mark(p)) { return Piece { take: usize(1), hex: true, cells: i64(4) }; } else { unit };
    if (iscntrl(i32(c))) { return Piece { take: usize(1), hex: true, cells: i64(4) }; } else { unit };
    let Char { bytes, cells, printable } = decode(p, state);
    if (cells == i64(-2)) { return not_valid(c); } else { unit };
    Piece { take: bytes, hex: if (printable) { false } else { true }, cells: cells }
}
fn valid_piece(p: span<read,u8>, c: u8, state: ref<write,mbstate_t>) -> Piece {
    let Char { bytes, cells, printable } = decode(p, state);
    if (cells == i64(-2)) { return not_valid(c); } else { unit };
    if (hex_mark(p)) { return Piece { take: usize(1), hex: true, cells: i64(4) }; } else { unit };
    Piece { take: bytes, hex: false, cells: cells }
}

export(c) fn mbs_safe_nwidth_core(nonnull s: span<read,u8>, nonnull state: ref<write,mbstate_t>, nonnull size: ref<write,usize>) -> i64 {
    let n = len(s);
    loop (at = usize(0), width = i64(0), size_now = usize(0)) {
        store(size, size_now);
        if (at < n) {
            let left = n - at;
            let p = subspan(s, at, left);
            let c = read(element(s, at));
            if (c == u8(0)) { break width; } else { unit };
            let Piece { take, hex, cells } = safe_piece(p, c, state);
            if (take == usize(0)) { break width; } else { unit };
            assert(take < usize(1000000000000000));
            assert(size_now < usize(1000000000000000));
            let quad = take * usize(4);
            let out = if (hex) { quad } else { take };
            let more = if (hex) { i64(quad) } else { cells };
            if (take <= left) { continue(at + take, add(width, more), size_now + out); } else { break width; };
        } else { break width; }
    }
}

struct Put { wrote: usize, full: bool }
fn put_all_hex(to: span<write,u8>, p: span<read,u8>) -> Put {
    let n = len(p);
    let m = len(to);
    loop (i = usize(0), at = usize(0)) {
        if (i < n) {
            let c = read(element(p, i));
            if (at <= m) {
                let room = m - at;
                if (room >= usize(5)) {
                    put_hex(subspan(to, at, usize(4)), c);
                    continue(i + usize(1), at + usize(4));
                } else { break Put { wrote: at, full: true }; }
            } else { break Put { wrote: at, full: true }; }
        } else { break Put { wrote: at, full: false }; }
    }
}
fn copy(to: span<write,u8>, p: span<read,u8>) -> Put {
    let n = len(p);
    if (len(to) <= n) { return Put { wrote: usize(0), full: true }; } else { unit };
    copy_elements(subspan(to, usize(0), n), p);
    Put { wrote: n, full: false }
}
fn contains(set: span<read,u8>, c: u8) -> bool {
    let n = len(set);
    loop (i = usize(0)) {
        if (i < n) { if (read(element(set, i)) == c) { break true; } else { continue(i + usize(1)); } } else { break false; }
    }
}
// writes the string and the 0 at its end
export(c) fn mbs_encode_core(nonnull s: span<read,u8>, nonnull to: span<write,u8>, nonnull keep: span<read,u8>, all: bool, nonnull state: ref<write,mbstate_t>) -> i64 {
    let n = len(s);
    let m = len(to);
    loop (at = usize(0), pos = usize(0), width = i64(0)) {
        if (pos < m) {
            store(element(to, pos), u8(0));
            if (at < n) {
                let left = n - at;
                let p = subspan(s, at, left);
                let c = read(element(s, at));
                let piece = if (all && contains(keep, c)) { Piece { take: usize(1), hex: false, cells: i64(0) } } else {
                    if (all) { safe_piece(p, c, state) } else { valid_piece(p, c, state) } };
                let Piece { take, hex, cells } = piece;
                if (take == usize(0)) { break width; } else { unit };
                if (take <= left) {
                    let next = at + take;
                    let from = subspan(s, at, take);
                    let room = m - pos;
                    let rest = subspan(to, pos, room);
                    let Put { wrote, full } = if (hex) { put_all_hex(rest, from) } else { copy(rest, from) };
                    let more = if (hex) { count(wrote) } else { if (full) { i64(0) } else { cells } };
                    if (wrote < room) {
                        let end = pos + wrote;
                        if (full) { store(element(to, end), u8(0)); break add(width, more); } else { continue(next, end, add(width, more)); }
                    } else { break width; }
                } else { break width; }
            } else { break width; }
        } else { break width; }
    }
}
