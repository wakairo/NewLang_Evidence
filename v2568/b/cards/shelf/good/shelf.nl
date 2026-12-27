// A tag: `size` bytes of the input at `at`, added `times` times. 0 times: it was taken away.
// `next` is the next tag with the same hash, counted from 1; 0 is the end.
struct Item { at: usize, size: usize, times: usize, next: usize }

fn hash(t: span<read,u8>) -> usize {
    loop (i = usize(0), h = usize(5381)) {
        if (i < len(t)) {
            let c = usize(read(element(t, i)));
            let low = h % usize(16777216);
            let up = low * usize(33);
            continue(i + usize(1), up + c);
        } else { break h; }
    }
}
fn same(x: span<read,u8>, y: span<read,u8>) -> bool {
    let n = len(x);
    if (n != len(y)) { return false; } else { unit };
    loop (i = usize(0)) {
        if (i < n) {
            if (read(element(x, i)) != read(element(y, i))) { return false; } else { continue(i + usize(1)); }
        } else { return true; }
    }
}
// Whether the tag `it` begins with `t`.
fn begins(text: span<read,u8>, it: Item, t: span<read,u8>) -> bool {
    let Item { at, size, times, next } = it;
    let n = len(t);
    if (n > size) { return false; } else { unit };
    if (at > len(text)) { return false; } else { unit };
    let left = len(text) - at;
    if (n > left) { return false; } else { unit };
    same(subspan(text, at, n), t)
}
// The number (from 1) of the tag `t`, or 0. Unlinks the tags that were taken away.
fn find(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>, slot: usize, t: span<read,u8>) -> usize {
    let n1 = len(heads); assert(slot < n1);
    loop (prev = usize(0), cur = read(element(heads, slot))) {
        if (cur == usize(0)) { return usize(0); } else { unit };
        let i = cur - usize(1);
        let n2 = len(items); assert(i < n2);
        let it = read(element(items, i));
        let Item { at, size, times, next } = it;
        if (times == usize(0)) {
            if (prev == usize(0)) { store(element(heads, slot), next) } else {
                let p = prev - usize(1);
                let n3 = len(items); assert(p < n3);
                let Item { at: a, size: s, times: m, next: old } = read(element(items, p));
                store(element(items, p), Item { at: a, size: s, times: m, next: next })
            };
            continue(prev, next);
        } else { unit };
        let hit = if (size == len(t)) { begins(text, it, t) } else { false };
        if (hit) { return cur; } else { continue(cur, next); }
    }
}
fn set_times(items: span<write,Item>, i: usize, times: usize) -> unit {
    let n4 = len(items); assert(i < n4);
    let Item { at, size, times: old, next } = read(element(items, i));
    store(element(items, i), Item { at: at, size: size, times: times, next: next })
}
// Adds the tag at `at`. Returns the new number of items.
fn add_tag(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>, count: usize, at: usize, size: usize) -> usize {
    let n5 = len(text); assert(at <= n5); let left = len(text) - at; assert(size <= left);
#if BUG == "stop"
    assert(size < usize(40));
#endif
    let t = subspan(text, at, size);
    let slots = len(heads); assert(slots > usize(0));
    let slot = hash(t) % slots;
    let k = find(text, items, heads, slot, t);
    if (k > usize(0)) {
        let i = k - usize(1); let n6 = len(items); assert(i < n6);
        let Item { at: a, size: s, times, next } = read(element(items, i));
        let up = if (times < usize(4294967295)) { times + usize(1) } else { times };
#if STAGE >= 1
        set_times(items, i, up);
#endif
        return count;
    } else { unit };
    let n7 = len(items); assert(count < n7);
    let first = read(element(heads, slot));
    store(element(items, count), Item { at: at, size: size, times: usize(1), next: first });
    let more = count + usize(1);
    store(element(heads, slot), more);
    more
}
fn drop_tag(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>, count: usize, at: usize, size: usize) -> unit {
    let n8 = len(text); assert(at <= n8); let left = len(text) - at; assert(size <= left);
    let t = subspan(text, at, size);
#if STAGE >= 4
    let star = if (size > usize(0)) { read(element(t, size - usize(1))) == u8(42) } else { false };
    if (star) {
        let head = subspan(t, usize(0), size - usize(1));
        let n9 = len(items); assert(count <= n9);
        loop (i = usize(0)) {
            if (i < count) {
                if (begins(text, read(element(items, i)), head)) { set_times(items, i, usize(0)) } else { unit };
                continue(i + usize(1));
            } else { return unit; }
        }
    } else { unit };
#endif
    let slots = len(heads); assert(slots > usize(0));
    let k = find(text, items, heads, hash(t) % slots, t);
    if (k > usize(0)) { set_times(items, k - usize(1), usize(0)) } else { unit }
}
#if STAGE >= 2
fn get_size(t: span<read,u8>, i: usize) -> usize {
    let n = len(t); assert(n >= usize(4)); let last = n - usize(4); assert(i <= last);
    loop (k = usize(0), v = usize(0)) {
        if (k < usize(4)) {
            let up = { let low = v % usize(16777216); low * usize(256) };
            continue(k + usize(1), up + usize(read(element(t, i + k))));
        } else { break v; }
    }
}
#else
fn get_size(t: span<read,u8>, i: usize) -> usize {
    let n = len(t); assert(n >= usize(2)); let last = n - usize(2); assert(i <= last);
    let hi = usize(read(element(t, i))); let lo = usize(read(element(t, i + usize(1)))); let up = hi * usize(256);
    up + lo
}
fn put2(t: span<write,u8>, i: usize, v: usize) -> unit {
    let n = len(t); assert(n >= usize(2)); let last = n - usize(2); assert(i <= last);
    let c = v / usize(256);
    store(element(t, i), u8(c % usize(256)));
    store(element(t, i + usize(1)), u8(v % usize(256)))
}
#endif
#if STAGE >= 1
fn put4(t: span<write,u8>, i: usize, v: usize) -> unit {
    let n = len(t); assert(n >= usize(4)); let last = n - usize(4); assert(i <= last);
    let a = v / usize(16777216); let b = v / usize(65536); let c = v / usize(256);
    store(element(t, i), u8(a % usize(256)));
    store(element(t, i + usize(1)), u8(b % usize(256)));
    store(element(t, i + usize(2)), u8(c % usize(256)));
    store(element(t, i + usize(3)), u8(v % usize(256)))
}
#endif
struct End { count: usize, code: i32 }
fn read_all(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>) -> End {
    let n = len(text);
    loop (i = usize(0), count = usize(0)) {
        if (i >= n) { break End { count: count, code: i32(0) }; } else { unit };
        let left = n - i;
#if STAGE >= 2
        if (left < usize(5)) { break End { count: count, code: i32(1) }; } else { unit };
#else
        if (left < usize(3)) { break End { count: count, code: i32(1) }; } else { unit };
#endif
        let kind = read(element(text, i));
        let size = get_size(text, i + usize(1));
#if STAGE >= 2
        let room = left - usize(5);
#else
        let room = left - usize(3);
#endif
        if (size > room) { break End { count: count, code: i32(1) }; } else { unit };
#if STAGE >= 2
        let at = i + usize(5);
#else
        let at = i + usize(3);
#endif
        let now = if (kind == u8(65)) { add_tag(text, items, heads, count, at, size) } else {
            if (kind != u8(68)) { break End { count: count, code: i32(1) }; } else { unit };
            drop_tag(text, items, heads, count, at, size);
            count
        };
        continue(at + size, now);
    }
}
// Whether all the tags fit. Nothing may be written when they do not.
fn fits(items: span<read,Item>, count: usize, cap: usize) -> bool {
    let n12 = len(items); assert(count <= n12);
    loop (i = usize(0), left = cap) {
        if (i >= count) { return true; } else { unit };
        let Item { at, size, times, next } = read(element(items, i));
        if (times == usize(0)) { continue(i + usize(1), left); } else { unit };
#if STAGE >= 2
        let head = usize(8);
#elif STAGE >= 1
        let head = usize(6);
#else
        let head = usize(2);
#endif
        if (left < head) { return false; } else { unit };
        let room = left - head;
#if BUG == "cap"
        if (size >= room) { return false; } else { unit };
#else
        if (size > room) { return false; } else { unit };
#endif
        continue(i + usize(1), room - size);
    }
}
// Writes the tags. None: they do not fit.
fn write_all(text: span<read,u8>, items: span<read,Item>, count: usize, out: span<write,u8>) -> Option<usize> {
    let n10 = len(items); assert(count <= n10);
    let cap = len(out);
#if BUG != "partial"
    if (fits(items, count, cap)) { unit } else { return Option<usize>::None; };
#endif
    loop (i = usize(0), used = usize(0)) {
        if (i >= count) { return Option<usize>::Some(used); } else { unit };
        let Item { at, size, times, next } = read(element(items, i));
        if (times == usize(0)) { continue(i + usize(1), used); } else { unit };
        assert(used <= cap);
        let left = cap - used;
#if STAGE >= 2
        if (left < usize(8)) { return Option<usize>::None; } else { unit };
        let room = left - usize(8);
#elif STAGE >= 1
        if (left < usize(6)) { return Option<usize>::None; } else { unit };
        let room = left - usize(6);
#else
        if (left < usize(2)) { return Option<usize>::None; } else { unit };
        let room = left - usize(2);
#endif
        if (size > room) { return Option<usize>::None; } else { unit };
#if STAGE >= 2
        put4(out, used, size);
        put4(out, used + usize(4), times);
#elif STAGE >= 1
        put2(out, used, size);
        put4(out, used + usize(2), times);
#else
        put2(out, used, size);
#endif
        let n11 = len(text); assert(at <= n11); let rest = len(text) - at; assert(size <= rest);
#if STAGE >= 2
        let to = used + usize(8);
#elif STAGE >= 1
        let to = used + usize(6);
#else
        let to = used + usize(2);
#endif
        copy_elements(subspan(out, to, size), subspan(text, at, size));
        continue(i + usize(1), to + size);
    }
}
export(c) fn run(nonnull in: span<read,u8>, nonnull out: span<write,u8>, nonnull used: ref<write,usize>) -> i32 {
    store(used, usize(0));
#if STAGE >= 2
    let most = { let c = len(in) / usize(5); c + usize(1) };
#else
    let most = { let c = len(in) / usize(3); c + usize(1) };
#endif
    let items = match try_heap_array<Item>(most) { None => { return i32(3); }, Some(x) => { x }, };
    let heads = match try_heap_array<usize>(most) { None => { release_heap(items); return i32(3); }, Some(x) => { x }, };
    let End { count, code } = loan_write(items) { |a| loan_write(heads) { |b| read_all(in, array_span(a), array_span(b)) } };
#if STAGE < 3
    if (code != i32(0)) { release_heap(items); release_heap(heads); return code; } else { unit };
#endif
    let wrote = loan_read(items) { |a| write_all(in, array_span(a), count, out) };
    release_heap(items); release_heap(heads);
    match wrote { None => { i32(2) }, Some(n) => { store(used, n); code }, }
}
