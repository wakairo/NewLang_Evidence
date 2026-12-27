struct Image { bytes: HeapArray<u8>, used: usize, count: u32, sealed: bool }

struct Rec { id: u32, amount: u32, account: u16, other: u16, day: u16, kind: u8, flags: u8 }

struct Book { rows: HeapArray<Rec>, used: usize }

struct Account { number: u16, opened: u16, moves: u32, balance: i64 }

struct Ledger {
    accounts: HeapArray<Account>, used: usize,
    applied: u32, rejected: u32, skipped: u32,
}

struct Page { chars: HeapArray<u8>, used: usize, full: bool }

struct Place { at: usize, found: bool }

struct Header { count: u32, sum: u32, size: u16, version: u16 }

sum Opened { Ready(Book), Short(Image), BadHeader(Image), BadSum(Image), NoMemory(Image), }

sum Stored { Kept(Image), Full(Image), }

sum Step { Applied, Rejected(u8), Skipped, }

fn header_size() -> usize {
    usize(16)
}

fn record_size() -> usize {
    usize(24)
}

fn least(a: usize, b: usize) -> usize {
    if (a < b) { a } else { b }
}

fn most(a: usize, b: usize) -> usize {
    if (a > b) { a } else { b }
}

fn one_more(n: u32) -> u32 {
    if (n < u32(4294967295)) { n + u32(1) } else { n }
}

fn fits(all: usize, at: usize, count: usize) -> bool {
    if (at <= all) {
        let room = all - at;
        count <= room
    } else { false }
}

fn put_u8(s: span<write,u8>, at: usize, v: u8) -> bool {
    if (at < len(s)) {
        store(element(s, at), v);
        true
    } else { false }
}

fn put_u16(s: span<write,u8>, at: usize, v: u16) -> bool {
    if (at <= len(s)) {
        let room = len(s) - at;
        if (usize(2) <= room) {
            let part = subspan(s, at, usize(2));
            store(element(part, usize(0)), u8(v % u16(256)));
            store(element(part, usize(1)), u8(v / u16(256)));
            true
        } else { false }
    } else { false }
}

fn put_u32(s: span<write,u8>, at: usize, v: u32) -> bool {
    let low = u16(v % u32(65536));
    let high = u16(v / u32(65536));
    if (put_u16(s, at, low)) {
        if (at < usize(1000000000)) { put_u16(s, at + usize(2), high) } else { false }
    } else { false }
}

fn get_u8(s: span<read,u8>, at: usize) -> Option<u8> {
    if (at < len(s)) { Option<u8>::Some(read(element(s, at))) } else { Option<u8>::None }
}

fn get_u16(s: span<read,u8>, at: usize) -> Option<u16> {
    if (at <= len(s)) {
        let room = len(s) - at;
        if (usize(2) <= room) {
            let part = subspan(s, at, usize(2));
            let low = u16(read(element(part, usize(0))));
            let high = u16(read(element(part, usize(1))));
            let up = high * u16(256);
            Option<u16>::Some(up + low)
        } else { Option<u16>::None }
    } else { Option<u16>::None }
}

fn get_u32(s: span<read,u8>, at: usize) -> Option<u32> {
    if (at >= usize(1000000000)) { return Option<u32>::None; } else { unit };
    let next = if (at < usize(1000000000)) { at + usize(2) } else { at };
    match get_u16(s, at) {
        None => { Option<u32>::None },
        Some(low) => {
            match get_u16(s, next) {
                None => { Option<u32>::None },
                Some(high) => {
                    let up = u32(high) * u32(65536);
                    Option<u32>::Some(up + u32(low))
                },
            }
        },
    }
}

fn write_rec(s: span<write,u8>, r: Rec) -> bool {
    let a = put_u32(s, usize(0), r@id);
    let b = put_u16(s, usize(4), r@account);
    let c = put_u8(s, usize(6), r@kind);
    let d = put_u8(s, usize(7), r@flags);
    let e = put_u32(s, usize(8), r@amount);
    let f = put_u16(s, usize(12), r@day);
    let g = put_u16(s, usize(14), r@other);
    let h = put_u32(s, usize(16), u32(0));
    let i = put_u32(s, usize(20), u32(0));
    a && b && c && d && e && f && g && h && i
}

fn read_rec(s: span<read,u8>) -> Option<Rec> {
    let id = match get_u32(s, usize(0)) {
        None => { return Option<Rec>::None; },
        Some(v) => { v },
    };
    let account = match get_u16(s, usize(4)) {
        None => { return Option<Rec>::None; },
        Some(v) => { v },
    };
    let kind = match get_u8(s, usize(6)) {
        None => { return Option<Rec>::None; },
        Some(v) => { v },
    };
    let flags = match get_u8(s, usize(7)) {
        None => { return Option<Rec>::None; },
        Some(v) => { v },
    };
    let amount = match get_u32(s, usize(8)) {
        None => { return Option<Rec>::None; },
        Some(v) => { v },
    };
    let day = match get_u16(s, usize(12)) {
        None => { return Option<Rec>::None; },
        Some(v) => { v },
    };
    let other = match get_u16(s, usize(14)) {
        None => { return Option<Rec>::None; },
        Some(v) => { v },
    };
    Option<Rec>::Some(Rec {
        id: id, amount: amount, account: account, other: other,
        day: day, kind: kind, flags: flags,
    })
}

fn checksum(s: span<read,u8>) -> u32 {
    loop (i = usize(0), a = u32(1), b = u32(0)) {
        if (i < len(s)) {
            let small_a = a % u32(65521);
            let next_a = small_a + u32(read(element(s, i)));
            let kept_a = next_a % u32(65521);
            let small_b = b % u32(65521);
            let next_b = small_b + kept_a;
            continue(i + usize(1), kept_a, next_b % u32(65521));
        } else {
            let high = b % u32(65521);
            let low = a % u32(65521);
            let up = high * u32(65536);
            let whole = up + low;
            break whole;
        }
    }
}

fn new_image(room: usize) -> Option<Image> {
    let size = most(room, header_size());
    match try_heap_array<u8>(size) {
        None => { Option<Image>::None },
        Some(b) => {
            Option<Image>::Some(Image { bytes: b, used: usize(16), count: u32(0), sealed: false })
        },
    }
}

fn end_image(m: Image) -> usize {
    let Image { bytes, used, count, sealed } = m;
    release_heap(bytes);
    used
}

fn copy_front(to: span<write,u8>, from: span<read,u8>, count: usize) -> bool {
    if (count <= len(to)) {
        if (count <= len(from)) {
            copy_elements(subspan(to, usize(0), count), subspan(from, usize(0), count));
            true
        } else { false }
    } else { false }
}

fn reserve(m: Image, more: usize) -> Image {
    let have = loan_read(m) { |r| len(array_span(r@bytes)) };
    if (fits(have, m@used, more)) { m } else {
        let Image { bytes, used, count, sealed } = m;
        if (used < usize(1000000) && more < usize(1000000) && have < usize(1000000)) {
            let need = used + more;
            let size = most(need, have * usize(2));
            match try_heap_array<u8>(size) {
                None => { Image { bytes: bytes, used: used, count: count, sealed: sealed } },
                Some(larger) => {
                    let ok = loan_read(bytes) { |r| loan_write(larger) { |w|
                        copy_front(array_span(w), array_span(r), used)
                    } };
                    if (ok) {
                        release_heap(bytes);
                        Image { bytes: larger, used: used, count: count, sealed: false }
                    } else {
                        release_heap(larger);
                        Image { bytes: bytes, used: used, count: count, sealed: sealed }
                    }
                },
            }
        } else {
            Image { bytes: bytes, used: used, count: count, sealed: sealed }
        }
    }
}

fn append_rec(m: ref<write,Image>, r: Rec) -> bool {
    let all = array_span(m@bytes);
    let at = read(m@used);
    if (at <= len(all)) {
        let room = len(all) - at;
        if (usize(24) <= room) {
            if (write_rec(subspan(all, at, usize(24)), r)) {
                store(m@sealed, false);
                store(m@count, one_more(read(m@count)));
                store(m@used, at + usize(24));
                true
            } else { false }
        } else { false }
    } else { false }
}

fn add(m: Image, r: Rec) -> Stored {
    let roomy = reserve(m, record_size());
    let ok = loan_write(roomy) { |w| append_rec(w, r) };
    if (ok) { Stored::Kept(roomy) } else { Stored::Full(roomy) }
}

fn image_of(s: Stored) -> Image {
    match s {
        Kept(m) => { m },
        Full(m) => { m },
    }
}

fn append_all(m: ref<write,Image>, rows: span<read,Rec>) -> usize {
    loop (i = usize(0)) {
        if (i < len(rows)) {
            if (append_rec(m, read(element(rows, i)))) { continue(i + usize(1)); } else { return i; }
        } else { return i; }
    }
}

fn body_sum(all: span<read,u8>, used: usize) -> u32 {
    if (used <= len(all)) {
        if (used >= usize(16)) { checksum(subspan(all, usize(16), used - usize(16))) } else { u32(0) }
    } else { u32(0) }
}

fn seal(m: ref<write,Image>) -> bool {
    let all = array_span(m@bytes);
    let mark = Array<u8,4>{u8(76), u8(68), u8(71), u8(49)};
    let named = loan_read(mark) { |r|
        let s = array_span(r);
        if (len(all) >= usize(4)) {
            copy_elements(subspan(all, usize(0), usize(4)), s);
            true
        } else { false }
    };
    let a = put_u16(all, usize(4), u16(1));
    let b = put_u16(all, usize(6), u16(24));
    let c = put_u32(all, usize(8), read(m@count));
    let d = put_u32(all, usize(12), body_sum(all, read(m@used)));
    let ok = named && a && b && c && d;
    store(m@sealed, ok);
    ok
}

fn has_mark(all: span<read,u8>) -> bool {
    let mark = Array<u8,4>{u8(76), u8(68), u8(71), u8(49)};
    loan_read(mark) { |r|
        let want = array_span(r);
        if (len(all) >= usize(4)) {
            loop (i = usize(0)) {
                if (i < len(want)) {
                    if (i < len(all)) {
                        if (read(element(all, i)) == read(element(want, i))) {
                            continue(i + usize(1));
                        } else { break false; }
                    } else { break false; }
                } else { break true; }
            }
        } else { false }
    }
}

fn read_header(all: span<read,u8>) -> Option<Header> {
    if (has_mark(all)) { unit } else { return Option<Header>::None; };
    let version = match get_u16(all, usize(4)) {
        None => { return Option<Header>::None; },
        Some(v) => { v },
    };
    let size = match get_u16(all, usize(6)) {
        None => { return Option<Header>::None; },
        Some(v) => { v },
    };
    let count = match get_u32(all, usize(8)) {
        None => { return Option<Header>::None; },
        Some(v) => { v },
    };
    match get_u32(all, usize(12)) {
        None => { Option<Header>::None },
        Some(v) => { Option<Header>::Some(Header { count: count, sum: v, size: size, version: version }) },
    }
}

fn verify(m: ref<read,Image>) -> u8 {
    let all = array_span(m@bytes);
    let used = read(m@used);
    let h = match read_header(all) {
        None => { return u8(2); },
        Some(v) => { v },
    };
    if (h@version != u16(1) || h@size != u16(24)) { return u8(2); } else { unit };
    if (used < usize(16) || used > len(all)) { return u8(1); } else { unit };
    let body = if (used >= usize(16)) { used - usize(16) } else { usize(0) };
    let whole = body / usize(24);
    let extra = body % usize(24);
    if (usize(h@count) != whole || extra != usize(0)) { return u8(1); } else { unit };
    if (body_sum(all, used) == h@sum) { u8(0) } else { u8(3) }
}

fn decode(m: ref<read,Image>, rows: span<write,Rec>) -> usize {
    let all = array_span(m@bytes);
    loop (i = usize(0), at = usize(16)) {
        if (i < len(rows)) {
            if (at <= len(all)) {
                let room = len(all) - at;
                if (usize(24) <= room) {
                    match read_rec(subspan(all, at, usize(24))) {
                        None => { return i; },
                        Some(r) => {
                            store(element(rows, i), r);
                            continue(i + usize(1), at + usize(24));
                        },
                    }
                } else { return i; }
            } else { return i; }
        } else { return i; }
    }
}

fn open(m: Image) -> Opened {
    let code = loan_read(m) { |r| verify(r) };
    if (code == u8(1)) { return Opened::Short(m); } else { unit };
    if (code == u8(2)) { return Opened::BadHeader(m); } else { unit };
    if (code == u8(3)) { return Opened::BadSum(m); } else { unit };
    let n = usize(m@count);
    match try_heap_array<Rec>(n) {
        None => { Opened::NoMemory(m) },
        Some(rows) => {
            let used = loan_read(m) { |r| loan_write(rows) { |w| decode(r, array_span(w)) } };
            let gone = end_image(m);
            Opened::Ready(Book { rows: rows, used: used })
        },
    }
}

fn end_book(b: Book) -> usize {
    let Book { rows, used } = b;
    release_heap(rows);
    used
}

fn rec_before(a: Rec, b: Rec) -> bool {
    let earlier = a@day < b@day;
    let same_day = a@day == b@day;
    let smaller_id = same_day && a@id < b@id;
    earlier || smaller_id
}

fn merge_run(from: span<read,Rec>, to: span<write,Rec>, lo: usize, mid: usize, hi: usize) -> unit {
    loop (i = lo, j = mid, k = lo) {
        if (k < hi) {
            let left_open = i < mid && i < len(from);
            let right_open = j < hi && j < len(from);
            let take_right = if (left_open) {
                if (right_open) { right_first(from, i, j) } else { false }
            } else { true };
            let at = if (take_right) { j } else { i };
            if (at < len(from)) {
                if (k < len(to)) {
                    store(element(to, k), read(element(from, at)));
                    if (take_right) {
                        continue(i, at + usize(1), k + usize(1));
                    } else {
                        continue(at + usize(1), j, k + usize(1));
                    }
                } else { break unit; }
            } else { break unit; }
        } else { break unit; }
    }
}

fn right_first(rows: span<read,Rec>, i: usize, j: usize) -> bool {
    if (i < len(rows)) {
        if (j < len(rows)) {
            rec_before(read(element(rows, j)), read(element(rows, i)))
        } else { false }
    } else { false }
}

fn merge_pass(from: span<read,Rec>, to: span<write,Rec>, width: usize) -> unit {
    let n = len(from);
    loop (lo = usize(0)) {
        if (lo < n) {
            let left = n - lo;
            let first = least(width, left);
            if (first <= left) {
                let mid = lo + first;
                let rest = if (mid <= n) { n - mid } else { usize(0) };
                let second = least(width, rest);
                let after = if (second <= rest) { rest - second } else { usize(0) };
                let hi = if (after <= n) { n - after } else { n };
                merge_run(from, to, lo, mid, hi);
                if (hi > lo) { continue(hi); } else { break unit; }
            } else { break unit; }
        } else { break unit; }
    }
}

fn sort_rows(rows: span<write,Rec>, spare: span<write,Rec>) -> bool {
    if (len(rows) == len(spare)) {
        loop (width = usize(1)) {
            if (width < len(rows)) {
                merge_pass(rows, spare, width);
                copy_elements(rows, spare);
                if (width < usize(1000000)) { continue(width * usize(2)); } else { break false; }
            } else { break true; }
        }
    } else { false }
}

fn sort_book(b: Book) -> Book {
    let n = loan_read(b) { |r| len(array_span(r@rows)) };
    match try_heap_array<Rec>(n) {
        None => { b },
        Some(spare) => {
            let ok = loan_write(b) { |w| loan_write(spare) { |s| sort_rows(array_span(w@rows), array_span(s)) } };
            release_heap(spare);
            b
        },
    }
}

fn is_sorted(rows: span<read,Rec>) -> bool {
    loop (i = usize(1)) {
        if (i < len(rows)) {
            let before = i - usize(1);
            if (right_first(rows, before, i)) { return false; } else { continue(i + usize(1)); }
        } else { return true; }
    }
}

fn new_ledger(room: usize) -> Option<Ledger> {
    match try_heap_array<Account>(room) {
        None => { Option<Ledger>::None },
        Some(a) => {
            Option<Ledger>::Some(Ledger {
                accounts: a, used: usize(0),
                applied: u32(0), rejected: u32(0), skipped: u32(0),
            })
        },
    }
}

fn end_ledger(l: Ledger) -> u32 {
    let Ledger { accounts, used, applied, rejected, skipped } = l;
    release_heap(accounts);
    rejected
}

fn locate(all: span<read,Account>, number: u16) -> Place {
    loop (lo = usize(0), hi = len(all)) {
        if (lo < hi) {
            let gap = hi - lo;
            let half = gap / usize(2);
            let mid = lo + half;
            if (mid < len(all)) {
                let e = element(all, mid);
                let here = read(e@number);
                if (here == number) { return Place { at: mid, found: true }; } else {
                    if (here < number) { continue(mid + usize(1), hi); } else { continue(lo, mid); }
                }
            } else { return Place { at: lo, found: false }; }
        } else { return Place { at: lo, found: false }; }
    }
}

fn find_account(l: ref<read,Ledger>, number: u16) -> Place {
    let all = array_span(l@accounts);
    let used = read(l@used);
    if (used <= len(all)) { locate(subspan(all, usize(0), used), number) } else {
        Place { at: usize(0), found: false }
    }
}

fn open_gap(all: span<write,Account>, at: usize, used: usize) -> unit {
    loop (j = used) {
        if (j > at) {
            if (j < len(all)) {
                let before = j - usize(1);
                store(element(all, j), read(element(all, before)));
                continue(before);
            } else { break unit; }
        } else { break unit; }
    }
}

fn open_account(l: ref<write,Ledger>, number: u16, day: u16) -> Step {
    let place = find_account(l, number);
    if (place@found) { return Step::Rejected(u8(1)); } else { unit };
    let all = array_span(l@accounts);
    let used = read(l@used);
    let at = place@at;
    if (used < len(all)) {
        if (at <= used) {
            open_gap(all, at, used);
            store(l@used, used + usize(1));
            store(element(all, read(l@used)), Account { number: number, opened: day, moves: u32(0), balance: i64(0) });
            Step::Applied
        } else { Step::Rejected(u8(2)) }
    } else { Step::Rejected(u8(3)) }
}

fn change(l: ref<write,Ledger>, number: u16, by: i64) -> bool {
    let place = find_account(l, number);
    let all = array_span(l@accounts);
    let at = place@at;
    if (place@found) {
        if (at < len(all)) {
            let e = element(all, at);
            let old = read(e@balance);
            if (old >= i64(0) && old <= i64(1000000000000)) {
                if (by >= i64(-4294967295) && by <= i64(4294967295)) {
                    let next = old + by;
                    if (next >= i64(0)) {
                        store(e@balance, next);
                        store(e@moves, one_more(read(e@moves)));
                        true
                    } else { false }
                } else { false }
            } else { false }
        } else { false }
    } else { false }
}

fn move_money(l: ref<write,Ledger>, r: Rec) -> Step {
    let size = i64(r@amount);
    let to = find_account(l, r@other);
    if (to@found) {
        if (r@account == r@other) { Step::Rejected(u8(6)) } else {
            if (change(l, r@account, i64(0) - size)) {
                if (change(l, r@other, size)) { Step::Applied } else { Step::Rejected(u8(7)) }
            } else { Step::Rejected(u8(5)) }
        }
    } else { Step::Rejected(u8(4)) }
}

fn step(l: ref<write,Ledger>, r: Rec) -> Step {
    let kind = r@kind;
    let size = i64(r@amount);
    let deleted = r@flags % u8(2);
    if (deleted == u8(1)) { return Step::Skipped; } else { unit };
    if (kind == u8(0)) { return open_account(l, r@account, r@day); } else { unit };
    if (kind == u8(1)) {
        if (change(l, r@account, size)) { return Step::Applied; } else { return Step::Rejected(u8(4)); }
    } else { unit };
    if (kind == u8(2)) {
        if (change(l, r@account, i64(0) - size)) { return Step::Applied; } else { return Step::Rejected(u8(5)); }
    } else { unit };
    if (kind == u8(3)) { move_money(l, r) } else { Step::Rejected(u8(9)) }
}

fn apply_all(l: ref<write,Ledger>, rows: span<read,Rec>) -> unit {
    loop (i = usize(0)) {
        if (i < len(rows)) {
            match step(l, read(element(rows, i))) {
                Applied => { store(l@applied, one_more(read(l@applied))) },
                Rejected(code) => { store(l@rejected, one_more(read(l@rejected))) },
                Skipped => { store(l@skipped, one_more(read(l@skipped))) },
            };
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn balance_of(l: ref<read,Ledger>, number: u16) -> Option<i64> {
    let place = find_account(l, number);
    let all = array_span(l@accounts);
    let at = place@at;
    if (place@found) {
        if (at < len(all)) {
            let e = element(all, at);
            Option<i64>::Some(read(e@balance))
        } else { Option<i64>::None }
    } else { Option<i64>::None }
}

fn put_char(p: ref<write,Page>, x: u8) -> unit {
    let all = array_span(p@chars);
    let at = read(p@used);
    if (at < len(all)) {
        store(element(all, at), x);
        store(p@used, at + usize(1))
    } else { store(p@full, true) }
}

fn put_right(p: ref<write,Page>, s: span<read,u8>, width: usize) -> unit {
    let blanks = if (len(s) < width) { width - len(s) } else { usize(0) };
    loop (i = usize(0)) {
        if (i < blanks) { put_char(p, u8(32)); continue(i + usize(1)); } else { break unit; }
    };
    loop (i = usize(0)) {
        if (i < len(s)) { put_char(p, read(element(s, i))); continue(i + usize(1)); } else { break unit; }
    }
}

fn digits_to(s: span<write,u8>, value: u64, point: usize) -> usize {
    loop (at = len(s), v = value, shown = usize(0)) {
        if (at > usize(0)) {
            let i = at - usize(1);
            let dot = point > usize(0) && shown == point;
            if (i < len(s)) {
                if (dot) {
                    store(element(s, i), u8(46));
                    continue(i, v, shown + usize(1));
                } else {
                    let d = u8(v % u64(10));
                    store(element(s, i), d + u8(48));
                    let rest = v / u64(10);
                    let enough = shown > point || point == usize(0);
                    let last = rest == u64(0) && enough;
                    if (last) { return i; } else {
                        if (shown < usize(100)) { continue(i, rest, shown + usize(1)); } else { return i; }
                    }
                }
            } else { return usize(0); }
        } else { return usize(0); }
    }
}

fn put_number(p: ref<write,Page>, value: u64, point: usize, width: usize) -> unit {
    let room = Array<u8,24>{
        u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32),
        u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32)
    };
    loan_write(room) { |w|
        let s = array_span(w);
        let from = digits_to(s, value, point);
        if (from <= len(s)) { put_right(p, subspan(s, from, len(s) - from), width) } else { unit }
    }
}

fn put_money(p: ref<write,Page>, value: i64) -> unit {
    if (value >= i64(0)) {
        put_number(p, u64(value), usize(2), usize(12))
    } else {
        let mark = Array<u8,8>{u8(110), u8(101), u8(103), u8(97), u8(116), u8(105), u8(118), u8(101)};
        loan_read(mark) { |r| put_right(p, array_span(r), usize(12)) }
    }
}

fn put_account(p: ref<write,Page>, a: Account) -> unit {
    put_number(p, u64(a@number), usize(0), usize(6));
    put_money(p, a@balance);
    put_number(p, u64(a@moves), usize(0), usize(6));
    put_char(p, u8(10))
}

fn put_accounts(p: ref<write,Page>, all: span<read,Account>) -> unit {
    loop (i = usize(0)) {
        if (i < len(all)) {
            put_account(p, read(element(all, i)));
            continue(i + usize(1));
        } else { break unit; }
    }
}

fn total(all: span<read,Account>) -> i64 {
    loop (i = usize(0), t = i64(0)) {
        if (i < len(all)) {
            let e = element(all, i);
            let b = read(e@balance);
            if (t >= i64(0) && t <= i64(1000000000000000)) {
                if (b >= i64(0) && b <= i64(1000000000000000)) {
                    continue(i + usize(1), t + b);
                } else { break i64(-1); }
            } else { break i64(-1); }
        } else { break t; }
    }
}

fn count_moves(all: span<read,Account>) -> u32 {
    loop (i = usize(0), t = u32(0)) {
        if (i < len(all)) {
            let e = element(all, i);
            let m = read(e@moves);
            if (t <= u32(1000000000) && m <= u32(1000000000)) {
                continue(i + usize(1), t + m);
            } else { break t; }
        } else { break t; }
    }
}

fn report(l: ref<read,Ledger>, p: ref<write,Page>) -> unit {
    let all = array_span(l@accounts);
    let used = read(l@used);
    let total_name = Array<u8,5>{u8(116), u8(111), u8(116), u8(97), u8(108)};
    let reject_name = Array<u8,6>{u8(114), u8(101), u8(106), u8(101), u8(99), u8(116)};
    if (used <= len(all)) {
        let part = subspan(all, usize(0), used);
        put_accounts(p, part);
        loan_read(total_name) { |r| put_right(p, array_span(r), usize(6)) };
        put_money(p, total(part));
        put_number(p, u64(count_moves(part)), usize(0), usize(6));
        put_char(p, u8(10));
        loan_read(reject_name) { |r| put_right(p, array_span(r), usize(6)) };
        put_number(p, u64(read(l@rejected)), usize(0), usize(12));
        put_number(p, u64(read(l@skipped)), usize(0), usize(6));
        put_char(p, u8(10))
    } else { unit }
}

fn page_is(p: ref<read,Page>, want: span<read,u8>) -> bool {
    let all = array_span(p@chars);
    let used = read(p@used);
    if (read(p@full)) { return false; } else { unit };
    if (used == len(want) && used <= len(all)) {
        loop (i = usize(0)) {
            if (i < used) {
                if (i < len(all)) {
                    if (read(element(all, i)) == read(element(want, i))) {
                        continue(i + usize(1));
                    } else { return false; }
                } else { return false; }
            } else { return true; }
        }
    } else { false }
}

fn end_page(p: Page) -> usize {
    let Page { chars, used, full } = p;
    release_heap(chars);
    used
}

fn compact(m: ref<write,Image>) -> usize {
    let all = array_span(m@bytes);
    let used = read(m@used);
    let kept = loop (from = usize(16), to = usize(16), n = usize(0)) {
        if (from < used && to <= from) {
            if (move_live(all, from, to)) {
                if (n < usize(1000000)) {
                    if (from < usize(100000000)) {
                        if (to < usize(100000000)) {
                            continue(from + usize(24), to + usize(24), n + usize(1));
                        } else { break n; }
                    } else { break n; }
                } else { break n; }
            } else {
                if (from < usize(100000000)) { continue(from + usize(24), to, n); } else { break n; }
            }
        } else { break n; }
    };
    if (kept < usize(1000000)) {
        let size = kept * usize(24);
        store(m@used, size + usize(16));
        store(m@count, u32(kept));
        store(m@sealed, false)
    } else { unit };
    kept
}

fn move_live(all: span<write,u8>, from: usize, to: usize) -> bool {
    if (fits(len(all), from, usize(24)) && fits(len(all), to, usize(24))) { unit } else { return false; };
    if (from > len(all) || to > len(all)) { return false; } else { unit };
    let from_room = if (from <= len(all)) { len(all) - from } else { usize(0) };
    let to_room = if (to <= len(all)) { len(all) - to } else { usize(0) };
    if (from <= len(all)) {
        if (to <= len(all)) {
            if (usize(24) <= from_room) {
                if (usize(24) <= to_room) {
                    let source = subspan(all, from, usize(24));
                    let deleted = read(element(source, usize(7))) % u8(2);
                    if (deleted == u8(1)) { false } else {
                        copy_elements(subspan(all, to, usize(24)), source);
                        true
                    }
                } else { false }
            } else { false }
        } else { false }
    } else { false }
}

fn tally(counts: ref<write,Array<u32,4>>, kind: u8) -> unit {
    let s = array_span(counts);
    let i = usize(kind);
    if (i < len(s)) { store(element(s, i), one_more(read(element(s, i)))) } else { unit }
}

fn count_kinds(rows: span<read,Rec>) -> Array<u32,4> {
    let counts = Array<u32,4>{u32(0), u32(0), u32(0), u32(0)};
    loan_write(counts) { |w|
        loop (i = usize(0)) {
            if (i < len(rows)) {
                let e = element(rows, i);
                tally(w, read(e@kind));
                continue(i + usize(1));
            } else { break unit; }
        }
    };
    counts
}

fn largest(rows: span<read,Rec>) -> Option<Rec> {
    if (len(rows) == usize(0)) { return Option<Rec>::None; } else { unit };
    let best = loop (i = usize(0), at = usize(0)) {
        if (i < len(rows)) {
            if (at < len(rows)) {
                let e = element(rows, i);
                let b = element(rows, at);
                if (read(e@amount) > read(b@amount)) { continue(i + usize(1), i); } else { continue(i + usize(1), at); }
            } else { break at; }
        } else { break at; }
    };
    if (best < len(rows)) { Option<Rec>::Some(read(element(rows, best))) } else { Option<Rec>::None }
}

fn rec(id: u32, account: u16, kind: u8, amount: u32, day: u16) -> Rec {
    Rec { id: id, amount: amount, account: account, other: u16(0), day: day, kind: kind, flags: u8(0) }
}

fn sample() -> Option<Image> {
    let start = match new_image(usize(64)) {
        None => { return Option<Image>::None; },
        Some(m) => { m },
    };
    let one = image_of(add(start, rec(u32(5), u16(100), u8(2), u32(20025), u16(4))));
    let two = image_of(add(one, rec(u32(3), u16(200), u8(0), u32(0), u16(1))));
    let three = image_of(add(two, rec(u32(8), u16(300), u8(1), u32(5), u16(2))));
    let rest = Array<Rec,6>{
        rec(u32(1), u16(100), u8(0), u32(0), u16(1)),
        Rec { id: u32(7), amount: u32(10000), account: u16(100), other: u16(200), day: u16(6), kind: u8(3), flags: u8(0) },
        rec(u32(6), u16(200), u8(2), u32(99999), u16(5)),
        Rec { id: u32(9), amount: u32(100), account: u16(100), other: u16(0), day: u16(7), kind: u8(2), flags: u8(1) },
        rec(u32(4), u16(200), u8(1), u32(12550), u16(3)),
        rec(u32(2), u16(100), u8(1), u32(50000), u16(2))
    };
    let roomy = reserve(three, usize(144));
    let added = loan_read(rest) { |r| loan_write(roomy) { |w| append_all(w, array_span(r)) } };
    let ok = loan_write(roomy) { |w| seal(w) };
    if (added == usize(6)) {
        if (ok) { Option<Image>::Some(roomy) } else { let n = end_image(roomy); Option<Image>::None }
    } else {
        let n = end_image(roomy);
        Option<Image>::None
    }
}

fn ready(o: Opened) -> Option<Book> {
    match o {
        Ready(b) => { Option<Book>::Some(b) },
        Short(m) => { let n = end_image(m); Option<Book>::None },
        BadHeader(m) => { let n = end_image(m); Option<Book>::None },
        BadSum(m) => { let n = end_image(m); Option<Book>::None },
        NoMemory(m) => { let n = end_image(m); Option<Book>::None },
    }
}

fn test_report(want: span<read,u8>) -> u32 {
    let m = match sample() {
        None => { return u32(1); },
        Some(v) => { v },
    };
    let size = m@used;
    let b = match ready(open(m)) {
        None => { return u32(2); },
        Some(v) => { v },
    };
    let rough = loan_read(b) { |r| is_sorted(array_span(r@rows)) };
    let s = sort_book(b);
    let smooth = loan_read(s) { |r| is_sorted(array_span(r@rows)) };
    let l = match new_ledger(usize(4)) {
        None => { let n = end_book(s); return u32(3); },
        Some(v) => { v },
    };
    loan_read(s) { |r| loan_write(l) { |w| apply_all(w, array_span(r@rows)) } };
    let rows = end_book(s);
    let applied = l@applied;
    let page = match try_heap_array<u8>(usize(120)) {
        None => { let n = end_ledger(l); return u32(4); },
        Some(c) => { Page { chars: c, used: usize(0), full: false } },
    };
    loan_read(l) { |r| loan_write(page) { |w| report(r, w) } };
    let same = loan_read(page) { |p| page_is(p, want) };
    let shown = end_page(page);
    let rejected = end_ledger(l);
    if (size != usize(232) || rows != usize(9) || shown != usize(100)) { return u32(5); } else { unit };
    if (rough) { return u32(6); } else { unit };
    if (applied != u32(6) || rejected != u32(2)) { return u32(7); } else { unit };
    if (same && smooth) { u32(0) } else { u32(8) }
}

fn flip(m: ref<write,Image>, at: usize) -> unit {
    let all = array_span(m@bytes);
    if (at < len(all)) {
        let e = element(all, at);
        store(e, u8(255) - read(e))
    } else { unit }
}

fn test_damage(at: usize) -> u8 {
    let m = match sample() {
        None => { return u8(1); },
        Some(v) => { v },
    };
    loan_write(m) { |w| flip(w, at) };
    match open(m) {
        Ready(b) => { let n = end_book(b); u8(2) },
        Short(k) => { mend(k, at, u8(10)) },
        BadHeader(k) => { mend(k, at, u8(20)) },
        BadSum(k) => { mend(k, at, u8(30)) },
        NoMemory(k) => { let n = end_image(k); u8(3) },
    }
}

fn mend(m: Image, at: usize, code: u8) -> u8 {
    loan_write(m) { |w| flip(w, at) };
    match ready(open(m)) {
        None => { u8(4) },
        Some(b) => {
            let n = end_book(b);
            if (n == usize(9)) { if (code < u8(100)) { code + u8(1) } else { u8(5) } } else { u8(6) }
        },
    }
}

fn test_compact() -> u32 {
    let m = match sample() {
        None => { return u32(1); },
        Some(v) => { v },
    };
    let kept = loan_write(m) { |w| compact(w) };
    let ok = loan_write(m) { |w| seal(w) };
    let used = m@used;
    let b = match ready(open(m)) {
        None => { return u32(2); },
        Some(v) => { v },
    };
    let counts = loan_read(b) { |r| count_kinds(array_span(r@rows)) };
    let top = loan_read(b) { |r| largest(array_span(r@rows)) };
    let rows = end_book(b);
    if (kept != usize(8) || used != usize(208) || rows != usize(8)) { return u32(3); } else { unit };
    let mixed = loan_read(counts) { |r|
        let s = array_span(r);
        let a = read(element(s, usize(0))) == u32(2);
        let b = read(element(s, usize(1))) == u32(3);
        let c = read(element(s, usize(2))) == u32(2);
        let d = read(element(s, usize(3))) == u32(1);
        a && b && c && d
    };
    if (mixed && ok) { unit } else { return u32(4); };
    match top {
        None => { u32(5) },
        Some(r) => { r@amount },
    }
}

fn test_lookup() -> i64 {
    let l = match new_ledger(usize(3)) {
        None => { return i64(1); },
        Some(v) => { v },
    };
    let done = loan_write(l) { |w|
        let a = applied(step(w, rec(u32(1), u16(30), u8(0), u32(0), u16(1))));
        let b = applied(step(w, rec(u32(2), u16(10), u8(0), u32(0), u16(1))));
        let c = applied(step(w, rec(u32(3), u16(20), u8(0), u32(0), u16(1))));
        let d = applied(step(w, rec(u32(4), u16(40), u8(0), u32(0), u16(1))));
        let e = applied(step(w, rec(u32(5), u16(20), u8(1), u32(77), u16(1))));
        let f = applied(step(w, rec(u32(6), u16(30), u8(9), u32(1), u16(1))));
        let first = a && b && c && e;
        let rest = d || f;
        if (rest) { false } else { first }
    };
    let twenty = loan_read(l) { |r| balance_of(r, u16(20)) };
    let forty = loan_read(l) { |r| balance_of(r, u16(40)) };
    let n = end_ledger(l);
    if (done) { unit } else { return i64(2); };
    match forty {
        None => { unit },
        Some(v) => { return i64(3); },
    };
    match twenty {
        None => { i64(4) },
        Some(v) => { v },
    }
}

fn applied(s: Step) -> bool {
    match s {
        Applied => { true },
        Rejected(code) => { false },
        Skipped => { false },
    }
}

fn main() -> unit {
    let page = Array<u8,100>{
        u8(32), u8(32), u8(32), u8(49), u8(48), u8(48), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(49), u8(57),
        u8(57), u8(46), u8(55), u8(53), u8(32), u8(32), u8(32), u8(32), u8(32), u8(51), u8(10), u8(32), u8(32), u8(32),
        u8(50), u8(48), u8(48), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(50), u8(50), u8(53), u8(46), u8(53),
        u8(48), u8(32), u8(32), u8(32), u8(32), u8(32), u8(50), u8(10), u8(32), u8(116), u8(111), u8(116), u8(97), u8(108),
        u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(52), u8(50), u8(53), u8(46), u8(50), u8(53), u8(32), u8(32),
        u8(32), u8(32), u8(32), u8(53), u8(10), u8(114), u8(101), u8(106), u8(101), u8(99), u8(116), u8(32), u8(32), u8(32),
        u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(32), u8(50), u8(32), u8(32), u8(32), u8(32), u8(32),
        u8(49), u8(10)
    };
    let a = loan_read(page) { |p| test_report(array_span(p)) };
    assert(a == u32(0));
    let b = test_damage(usize(50));
    assert(b == u8(31));
    let c = test_damage(usize(1));
    assert(c == u8(21));
    let d = test_damage(usize(8));
    assert(d == u8(11));
    let e = test_compact();
    assert(e == u32(99999));
    let f = test_lookup();
    assert(f == i64(77));
}
