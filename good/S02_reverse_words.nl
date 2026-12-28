struct Range { start: usize, count: usize }

fn trim(text: span<read,u8>) -> Range {
    let n = len(text);
    let start = loop (i = usize(0)) {
        if (i < n) {
            if (read(element(text, i)) == u8(32)) { continue(i + usize(1)); } else { break i; }
        } else { break n; }
    };
    let end = loop (j = n) {
        if (j > start && j <= n) {
            let last = j - usize(1);
            if (read(element(text, last)) == u8(32)) { continue(last); } else { break j; }
        } else { break start; }
    };
    assert(start <= end);
    Range { start: start, count: end - start }
}

fn word_start(text: span<read,u8>, end: usize) -> usize {
    loop (i = end) {
        if (i > usize(0) && i <= len(text)) {
            let before = i - usize(1);
            if (read(element(text, before)) == u8(32)) { break i; } else { continue(before); }
        } else { break usize(0); }
    }
}

fn skip_back(text: span<read,u8>, end: usize) -> usize {
    loop (i = end) {
        if (i > usize(0) && i <= len(text)) {
            let before = i - usize(1);
            if (read(element(text, before)) == u8(32)) { continue(before); } else { break i; }
        } else { break usize(0); }
    }
}

fn reverse_words(text: span<read,u8>, out: span<write,u8>) -> Option<usize> {
    let whole = trim(text);
    assert(whole@start <= len(text) && whole@count <= len(text) - whole@start);
    let body = subspan(text, whole@start, whole@count);
    loop (end = whole@count, used = usize(0)) {
        if (end == usize(0)) {
            break Option<usize>::Some(used);
        } else {
            let start = word_start(body, end);
            assert(start <= end && end <= len(body) && used <= len(out));
            let size = end - start;
            let gap = if (used == usize(0)) { usize(0) } else { usize(1) };
            let room = len(out) - used;
            if (gap <= room && size <= room - gap) {
                if (gap == usize(1)) { store(element(out, used), u8(32)); } else { };
                copy_elements(subspan(out, used + gap, size), subspan(body, start, size));
                continue(skip_back(body, start), used + gap + size);
            } else {
                break Option<usize>::None;
            }
        }
    }
}

fn same(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) == len(b)) {
        loop (i = usize(0)) {
            if (i < len(a) && i < len(b)) {
                if (read(element(a, i)) == read(element(b, i))) { continue(i + usize(1)); } else { break false; }
            } else { break true; }
        }
    } else { false }
}

fn check(text: span<read,u8>, want: span<read,u8>) -> bool {
    let out = Array<u8,16>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    loan_write(out) { |w|
        let room = array_span(w);
        match reverse_words(text, room) {
            None => { false },
            Some(n) => { if (n <= len(room)) { same(subspan(room, usize(0), n), want) } else { false } },
        }
    }
}

fn main() -> unit {
    let first = Array<u8,18>{
        u8(32), u8(32), u8(114), u8(101), u8(100), u8(32), u8(103), u8(114), u8(101), u8(101), u8(110), u8(32), u8(32), u8(98), u8(108), u8(117),
        u8(101), u8(32)
    };
    let first_want = Array<u8,14>{
        u8(98), u8(108), u8(117), u8(101), u8(32), u8(103), u8(114), u8(101), u8(101), u8(110), u8(32), u8(114), u8(101), u8(100)
    };
    let a = loan_read(first) { |r| loan_read(first_want) { |w| check(array_span(r), array_span(w)) } };
    assert(a);
    let second = Array<u8,3>{u8(32), u8(32), u8(32)};
    let second_want = Array<u8,0>{};
    let b = loan_read(second) { |r| loan_read(second_want) { |w| check(array_span(r), array_span(w)) } };
    assert(b);
    let third = Array<u8,27>{
        u8(116), u8(104), u8(105), u8(115), u8(32), u8(111), u8(110), u8(101), u8(32), u8(105), u8(115), u8(32), u8(116), u8(111), u8(111), u8(32),
        u8(108), u8(111), u8(110), u8(103), u8(32), u8(116), u8(111), u8(32), u8(102), u8(105), u8(116)
    };
    let c = loan_read(third) { |r| check(array_span(r), array_span(r)) };
    assert(!c);
}
