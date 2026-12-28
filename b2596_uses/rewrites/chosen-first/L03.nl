fn check_value(data: span<read,u8>) -> u32 {
    let m = u32(65521);
    let n = len(data);
    loop (i = usize(0), low = u32(1), high = u32(0)) {
        if (i == n) { return high * u32(65536) + low; } else { };
        if (i > n) { return u32(1); } else { };
        assert(low < m && high < m);
        let a = low + u32(read(element(data, i)));
        let next_low = if (a < m) { a } else { a - m };
        let b = high + next_low;
        continue(i + usize(1), next_low, if (b < m) { b } else { b - m });
    }
}
fn can_take(from: usize, size: usize, whole: usize) -> bool {
    if (from > whole) { false } else { size <= whole - from }
}
fn unpack_payload(payload: span<read,u8>, out: span<write,u8>) -> Option<usize> {
    let end = len(payload);
    let full = len(out);
    let stop = loop (from = usize(0), to = usize(0)) {
        if (from >= end) { if (to == full) { return Option<usize>::None; } else { break from; } } else { };
        let tag = usize(read(element(payload, from)));
        let first = from + usize(1);
        if (tag >= usize(128)) {
            if (first >= end) { break from; } else { };
            let back = usize(read(element(payload, first)));
            let size = tag - usize(125);
            if (!copy_back(out, to, back + usize(1), size)) { break from; } else { };
            assert(to <= full && size <= full - to);
            continue(first + usize(1), to + size);
        } else { };
        let size = tag + usize(1);
        if (!can_take(first, size, end) || !can_take(to, size, full)) { break from; } else { };
        assert(first <= end && size <= end - first);
        assert(to <= full && size <= full - to);
        loop (k = usize(0)) {
            if (k < size) {
                store(element(out, to + k), read(element(payload, first + k)));
                continue(k + usize(1));
            } else { break unit; }
        };
        continue(first + size, to + size);
    };
    Option<usize>::Some(stop)
}
