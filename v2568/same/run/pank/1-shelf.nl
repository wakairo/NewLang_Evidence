// A tag: `size` bytes of the input at `at`, added `times` times. 0 times: it was taken away.
// `next` is the next tag with the same hash, counted from 1; 0 is the end.
struct Item { at: usize, size: usize, times: usize, next: usize }

// Lines with `//@` are ACSL: proof/prove copies them into the C and proves them with Frama-C/WP.
// linked, headed: each link is 0 or the number of a tag. placed: each tag lies in the input. kept: only links changed.
//@@ predicate linked{L}(Item *items, integer count) = \forall integer k; 0 <= k < count ==> items[k].next <= count;
//@@ predicate kept{A,B}(Item *items, integer n) = \forall integer k; 0 <= k < n ==> \at(items[k].at, A) == \at(items[k].at, B) &&
//@@   \at(items[k].size, A) == \at(items[k].size, B) && \at(items[k].times, A) == \at(items[k].times, B);
//@@ predicate headed{L}(size_t *heads, integer slots, integer count) = \forall integer s; 0 <= s < slots ==> heads[s] <= count;
//@@ predicate placed{L}(Item *items, integer count, integer n) = \forall integer k; 0 <= k < count ==>
//@@   items[k].at + items[k].size <= n && items[k].size <= 65535;
//@@ predicate counted{L}(Item *items, integer count) = \forall integer k; 0 <= k < count ==> items[k].times <= 4294967295;

//@ requires \valid_read(t.data + (0 .. t.length - 1));
//@ assigns \nothing;
fn hash(t: span<read,u8>) -> usize {
    //@ loop invariant i <= t.length;
    //@ loop assigns i, h;
    //@ loop variant t.length - i;
    loop (i = usize(0), h = usize(5381)) {
        if (i < len(t)) {
            let c = usize(read(element(t, i)));
            let low = h % usize(16777216);
            let up = low * usize(33);
            continue(i + usize(1), up + c);
        } else { break h; }
    }
}
//@ requires \valid_read(x.data + (0 .. x.length - 1)) && \valid_read(y.data + (0 .. y.length - 1));
//@ assigns \nothing;
fn same(x: span<read,u8>, y: span<read,u8>) -> bool {
    let n = len(x);
    if (n != len(y)) { return false; } else { unit };
    //@ loop invariant i <= n;
    //@ loop assigns i;
    //@ loop variant n - i;
    loop (i = usize(0)) {
        if (i < n) {
            if (read(element(x, i)) != read(element(y, i))) { return false; } else { continue(i + usize(1)); }
        } else { return true; }
    }
}
// Whether the tag `it` begins with `t`.
//@ requires \valid_read(text.data + (0 .. text.length - 1)) && \valid_read(t.data + (0 .. t.length - 1));
//@ assigns \nothing;
fn begins(text: span<read,u8>, it: Item, t: span<read,u8>) -> bool {
    let Item { at, size, times, next } = it;
    let n = len(t);
    if (n > size) { return false; } else { unit };
    if (at > len(text)) { return false; } else { unit };
    let left = len(text) - at;
    if (n > left) { return false; } else { unit };
    same(subspan(text, at, n), t)
}
//@ requires \valid(items.data + (0 .. items.length - 1)) && i < items.length;
//@ assigns items.data[i];
//@ ensures items.data[i].at == it.at && items.data[i].size == it.size;
//@ ensures items.data[i].times == it.times && items.data[i].next == it.next;
//@ ensures \forall integer k; 0 <= k < items.length && k != i ==> items.data[k].at == \old(items.data[k].at) &&
//@   items.data[k].size == \old(items.data[k].size) && items.data[k].times == \old(items.data[k].times) && items.data[k].next == \old(items.data[k].next);
fn set_item(items: span<write,Item>, i: usize, it: Item) -> unit {
    let n0 = len(items); assert(i < n0);
    store(element(items, i), it)
}
// Takes the tag after `prev` out of its list; `next` is the one after it. No `prev`: it is the first one.
//@ requires \valid(items.data + (0 .. items.length - 1)) && \valid(heads.data + (0 .. heads.length - 1));
//@ requires \separated(items.data + (0 .. items.length - 1), heads.data + (0 .. heads.length - 1));
//@ requires slot < heads.length && count <= items.length && prev <= count && next <= count;
//@ requires linked(items.data, count);
//@ requires headed(heads.data, heads.length, count);
//@ requires placed(items.data, count, text.length);
//@ requires counted(items.data, count);
//@ assigns items.data[0 .. items.length - 1], heads.data[0 .. heads.length - 1];
//@ ensures linked(items.data, count);
//@ ensures headed(heads.data, heads.length, count);
//@ ensures placed(items.data, count, text.length);
//@ ensures counted(items.data, count);
//@ ensures kept{Pre,Post}(items.data, items.length);
fn unlink(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>, count: usize, slot: usize, prev: usize, next: usize) -> unit {
    let n1 = len(heads); assert(slot < n1);
    if (prev == usize(0)) { store(element(heads, slot), next) } else {
        let p = prev - usize(1);
        let n3 = len(items); assert(p < n3);
        let Item { at, size, times, next: old } = read(element(items, p));
        set_item(items, p, Item { at: at, size: size, times: times, next: next })
    }
}
// Puts the tag `cur` first in its list. `prev` is the one before it, not 0; `next` is the one after it.
//@ requires \valid(items.data + (0 .. items.length - 1)) && \valid(heads.data + (0 .. heads.length - 1));
//@ requires \separated(items.data + (0 .. items.length - 1), heads.data + (0 .. heads.length - 1));
//@ requires slot < heads.length && count <= items.length && prev <= count && next <= count && 0 < prev && 0 < cur <= count;
//@ requires linked(items.data, count);
//@ requires headed(heads.data, heads.length, count);
//@ requires placed(items.data, count, text.length);
//@ requires counted(items.data, count);
//@ assigns items.data[0 .. items.length - 1], heads.data[0 .. heads.length - 1];
//@ ensures linked(items.data, count);
//@ ensures headed(heads.data, heads.length, count);
//@ ensures placed(items.data, count, text.length);
//@ ensures counted(items.data, count);
//@ ensures kept{Pre,Post}(items.data, items.length);
fn to_front(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>, count: usize, slot: usize, prev: usize, cur: usize, next: usize) -> unit {
    unlink(text, items, heads, count, slot, prev, next);
    let n1 = len(heads); assert(slot < n1);
    let first = read(element(heads, slot));
    assert(cur > usize(0)); let i = cur - usize(1);
    let n2 = len(items); assert(i < n2);
    let Item { at, size, times, next: old } = read(element(items, i));
    set_item(items, i, Item { at: at, size: size, times: times, next: first });
    store(element(heads, slot), cur)
}
// The same answer as `find`, without the lists: looks at every tag. Slow; `find` needs it only if a list had a ring.
//@ requires \valid_read(text.data + (0 .. text.length - 1)) && \valid_read(t.data + (0 .. t.length - 1));
//@ requires \valid(items.data + (0 .. items.length - 1)) && count <= items.length;
//@ assigns \nothing;
//@ ensures \result <= count;
fn scan(text: span<read,u8>, items: span<write,Item>, count: usize, t: span<read,u8>) -> usize {
    let n = len(items); assert(count <= n);
    //@ loop invariant i <= count;
    //@ loop assigns i;
    //@ loop variant count - i;
    loop (i = usize(0)) {
        if (i >= count) { return usize(0); } else { unit };
        let it = read(element(items, i));
        let Item { at, size, times, next } = it;
        let hit = if (times > usize(0) && size == len(t)) { begins(text, it, t) } else { false };
        if (hit) { return i + usize(1); } else { continue(i + usize(1)); }
    }
}
// The number (from 1) of the tag `t`, or 0. Unlinks the tags that were taken away, and moves the one it finds to the front.
//@ requires \valid_read(text.data + (0 .. text.length - 1));
//@ requires \valid(items.data + (0 .. items.length - 1)) && \valid(heads.data + (0 .. heads.length - 1));
//@ requires \separated(items.data + (0 .. items.length - 1), heads.data + (0 .. heads.length - 1));
//@ requires \valid_read(t.data + (0 .. t.length - 1)) && slot < heads.length;
//@ requires count <= items.length;
//@ requires linked(items.data, count);
//@ requires headed(heads.data, heads.length, count);
//@ requires placed(items.data, count, text.length);
//@ requires counted(items.data, count);
//@ assigns items.data[0 .. items.length - 1], heads.data[0 .. heads.length - 1];
//@ ensures \result <= count;
//@ ensures linked(items.data, count);
//@ ensures headed(heads.data, heads.length, count);
//@ ensures placed(items.data, count, text.length);
//@ ensures counted(items.data, count);
//@ ensures kept{Pre,Post}(items.data, items.length);
fn find(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>, count: usize, slot: usize, t: span<read,u8>) -> usize {
    let n1 = len(heads); assert(slot < n1);
    //@ loop invariant cur <= count && prev <= count && steps <= count;
    //@ loop invariant linked(items.data, count);
    //@ loop invariant headed(heads.data, heads.length, count);
    //@ loop invariant placed(items.data, count, text.length);
    //@ loop invariant counted(items.data, count);
    //@ loop invariant kept{Pre,Here}(items.data, items.length);
    //@ loop assigns steps, prev, cur, items.data[0 .. items.length - 1], heads.data[0 .. heads.length - 1];
    //@ loop variant count - steps;
    loop (steps = usize(0), prev = usize(0), cur = read(element(heads, slot))) {
        if (cur == usize(0)) { return usize(0); } else { unit };
        // Never true: a list has at most `count` tags. With this, the end of the loop does not hang on the shape of the lists.
        if (steps >= count) { break unit; } else { unit };
        let i = cur - usize(1);
        let n2 = len(items); assert(i < n2);
        let it = read(element(items, i));
        let Item { at, size, times, next } = it;
        if (times == usize(0)) {
            unlink(text, items, heads, count, slot, prev, next);
            continue(steps + usize(1), prev, next);
        } else { unit };
        let hit = if (size == len(t)) { begins(text, it, t) } else { false };
        if (hit) {
            if (prev > usize(0)) { to_front(text, items, heads, count, slot, prev, cur, next) } else { unit };
            return cur;
        } else { continue(steps + usize(1), cur, next); }
    };
    scan(text, items, count, t)
}
//@ requires \valid(items.data + (0 .. items.length - 1)) && i < items.length;
//@ assigns items.data[i];
//@ ensures items.data[i].at == \old(items.data[i].at) && items.data[i].size == \old(items.data[i].size);
//@ ensures items.data[i].next == \old(items.data[i].next) && items.data[i].times == times;
//@ ensures \forall integer k; 0 <= k < items.length && k != i ==> items.data[k].at == \old(items.data[k].at) &&
//@   items.data[k].size == \old(items.data[k].size) && items.data[k].times == \old(items.data[k].times) && items.data[k].next == \old(items.data[k].next);
fn set_times(items: span<write,Item>, i: usize, times: usize) -> unit {
    let n4 = len(items); assert(i < n4);
    let Item { at, size, times: old, next } = read(element(items, i));
    set_item(items, i, Item { at: at, size: size, times: times, next: next })
}
// Adds the tag at `at`. Returns the new number of items.
//@ requires \valid_read(text.data + (0 .. text.length - 1));
//@ requires \valid(items.data + (0 .. items.length - 1)) && \valid(heads.data + (0 .. heads.length - 1));
//@ requires \separated(items.data + (0 .. items.length - 1), heads.data + (0 .. heads.length - 1));
//@ requires count <= items.length;
//@ requires linked(items.data, count);
//@ requires headed(heads.data, heads.length, count);
//@ requires placed(items.data, count, text.length);
//@ requires counted(items.data, count);
//@ requires at + size <= text.length && size <= 65535 && heads.length > 0;
//@ requires count < items.length;
//@ assigns items.data[0 .. items.length - 1], heads.data[0 .. heads.length - 1];
//@ ensures count <= \result <= count + 1;
//@ ensures linked(items.data, \result);
//@ ensures headed(heads.data, heads.length, \result);
//@ ensures placed(items.data, \result, text.length);
//@ ensures counted(items.data, \result);
fn add_tag(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>, count: usize, at: usize, size: usize) -> usize {
    let n5 = len(text); assert(at <= n5); let left = len(text) - at; assert(size <= left);
    let t = subspan(text, at, size);
    let slots = len(heads); assert(slots > usize(0));
    let slot = hash(t) % slots;
    let k = find(text, items, heads, count, slot, t);
    if (k > usize(0)) {
        let i = k - usize(1); let n6 = len(items); assert(i < n6);
        let Item { at: a, size: s, times, next } = read(element(items, i));
        let up = if (times < usize(4294967295)) { times + usize(1) } else { times };
        set_times(items, i, up);
        return count;
    } else { unit };
    let n7 = len(items); assert(count < n7);
    let first = read(element(heads, slot));
    set_item(items, count, Item { at: at, size: size, times: usize(1), next: first });
    let more = count + usize(1);
    store(element(heads, slot), more);
    more
}
//@ requires \valid_read(text.data + (0 .. text.length - 1));
//@ requires \valid(items.data + (0 .. items.length - 1)) && \valid(heads.data + (0 .. heads.length - 1));
//@ requires \separated(items.data + (0 .. items.length - 1), heads.data + (0 .. heads.length - 1));
//@ requires count <= items.length;
//@ requires linked(items.data, count);
//@ requires headed(heads.data, heads.length, count);
//@ requires placed(items.data, count, text.length);
//@ requires counted(items.data, count);
//@ requires at + size <= text.length && size <= 65535 && heads.length > 0;
//@ assigns items.data[0 .. items.length - 1], heads.data[0 .. heads.length - 1];
//@ ensures linked(items.data, count);
//@ ensures headed(heads.data, heads.length, count);
//@ ensures placed(items.data, count, text.length);
//@ ensures counted(items.data, count);
fn drop_tag(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>, count: usize, at: usize, size: usize) -> unit {
    let n8 = len(text); assert(at <= n8); let left = len(text) - at; assert(size <= left);
    let t = subspan(text, at, size);
    let slots = len(heads); assert(slots > usize(0));
    let k = find(text, items, heads, count, hash(t) % slots, t);
    if (k > usize(0)) { set_times(items, k - usize(1), usize(0)) } else { unit }
}
//@ requires \valid_read(t.data + (0 .. t.length - 1)) && i + 2 <= t.length;
//@ assigns \nothing;
//@ ensures \result <= 65535;
fn get_size(t: span<read,u8>, i: usize) -> usize {
    let n = len(t); assert(n >= usize(2)); let last = n - usize(2); assert(i <= last);
    let hi = usize(read(element(t, i))); let lo = usize(read(element(t, i + usize(1)))); let up = hi * usize(256);
    up + lo
}
//@ requires \valid(t.data + (0 .. t.length - 1)) && i + 2 <= t.length && v <= 65535;
//@ assigns t.data[i .. i + 1];
fn put2(t: span<write,u8>, i: usize, v: usize) -> unit {
    let n = len(t); assert(n >= usize(2)); let last = n - usize(2); assert(i <= last);
    let c = v / usize(256);
    store(element(t, i), u8(c % usize(256)));
    store(element(t, i + usize(1)), u8(v % usize(256)))
}
//@ requires \valid(t.data + (0 .. t.length - 1)) && i + 4 <= t.length && v <= 4294967295;
//@ assigns t.data[i .. i + 3];
fn put4(t: span<write,u8>, i: usize, v: usize) -> unit {
    let n = len(t); assert(n >= usize(4)); let last = n - usize(4); assert(i <= last);
    let a = v / usize(16777216); let b = v / usize(65536); let c = v / usize(256);
    store(element(t, i), u8(a % usize(256)));
    store(element(t, i + usize(1)), u8(b % usize(256)));
    store(element(t, i + usize(2)), u8(c % usize(256)));
    store(element(t, i + usize(3)), u8(v % usize(256)))
}
struct End { count: usize, code: i32 }
//@ requires \valid_read(text.data + (0 .. text.length - 1));
//@ requires \valid(items.data + (0 .. items.length - 1)) && \valid(heads.data + (0 .. heads.length - 1));
//@ requires \separated(items.data + (0 .. items.length - 1), heads.data + (0 .. heads.length - 1));
//@ requires 3 * items.length > text.length && heads.length > 0;
//@ requires linked(items.data, 0);
//@ requires headed(heads.data, heads.length, 0);
//@ assigns items.data[0 .. items.length - 1], heads.data[0 .. heads.length - 1];
//@ ensures \result.count <= items.length;
//@ ensures placed(items.data, \result.count, text.length);
//@ ensures counted(items.data, \result.count);
fn read_all(text: span<read,u8>, items: span<write,Item>, heads: span<write,usize>) -> End {
    let n = len(text);
    //@ loop invariant i <= text.length && 3 * count <= i;
    //@ loop invariant linked(items.data, count);
    //@ loop invariant headed(heads.data, heads.length, count);
    //@ loop invariant placed(items.data, count, text.length);
    //@ loop invariant counted(items.data, count);
    //@ loop assigns i, count, items.data[0 .. items.length - 1], heads.data[0 .. heads.length - 1];
    //@ loop variant text.length - i;
    loop (i = usize(0), count = usize(0)) {
        if (i >= n) { break End { count: count, code: i32(0) }; } else { unit };
        let left = n - i;
        if (left < usize(3)) { break End { count: count, code: i32(1) }; } else { unit };
        let kind = read(element(text, i));
        let size = get_size(text, i + usize(1));
        let room = left - usize(3);
        if (size > room) { break End { count: count, code: i32(1) }; } else { unit };
        let at = i + usize(3);
        let now = if (kind == u8(65)) { add_tag(text, items, heads, count, at, size) } else {
            if (kind != u8(68)) { break End { count: count, code: i32(1) }; } else { unit };
            drop_tag(text, items, heads, count, at, size);
            count
        };
        continue(at + size, now);
    }
}
// Writes the tags. None: they do not fit.
//@ requires \valid_read(text.data + (0 .. text.length - 1)) && \valid_read(items.data + (0 .. items.length - 1));
//@ requires \valid(out.data + (0 .. out.length - 1));
//@ requires \separated(out.data + (0 .. out.length - 1), items.data + (0 .. items.length - 1));
//@ requires count <= items.length;
//@ requires placed(items.data, count, text.length);
//@ requires counted(items.data, count);
//@ assigns out.data[0 .. out.length - 1];
//@ ensures \result.tag == 1 || \result.tag == 2;
fn write_all(text: span<read,u8>, items: span<read,Item>, count: usize, out: span<write,u8>) -> Option<usize> {
    let n10 = len(items); assert(count <= n10);
    let cap = len(out);
    //@ loop invariant i <= count && used <= out.length;
    //@ loop invariant placed(items.data, count, text.length);
    //@ loop invariant counted(items.data, count);
    //@ loop assigns i, used, out.data[0 .. out.length - 1];
    //@ loop variant count - i;
    loop (i = usize(0), used = usize(0)) {
        if (i >= count) { return Option<usize>::Some(used); } else { unit };
        let Item { at, size, times, next } = read(element(items, i));
        if (times == usize(0)) { continue(i + usize(1), used); } else { unit };
        assert(used <= cap);
        let left = cap - used;
        if (left < usize(6)) { return Option<usize>::None; } else { unit };
        let room = left - usize(6);
        if (size > room) { return Option<usize>::None; } else { unit };
        put2(out, used, size);
        put4(out, used + usize(2), times);
        let n11 = len(text); assert(at <= n11); let rest = len(text) - at; assert(size <= rest);
        let to = used + usize(6);
        copy_elements(subspan(out, to, size), subspan(text, at, size));
        continue(i + usize(1), to + size);
    }
}
//@ requires in.data == pf_in && in.length == pf_n && out.data == pf_out && out.length == pf_cap && used == pf_used;
//@ requires \valid_read(in.data + (0 .. in.length - 1)) && \valid(out.data + (0 .. out.length - 1)) && \valid(used);
//@ requires \separated(in.data + (0 .. in.length - 1), out.data + (0 .. out.length - 1), used);
//@ requires in.length <= 0x4000000000000000 && out.length <= 0x4000000000000000;
export(c) fn run(nonnull in: span<read,u8>, nonnull out: span<write,u8>, nonnull used: ref<write,usize>) -> i32 {
    store(used, usize(0));
    let most = { let c = len(in) / usize(3); c + usize(1) };
    let items = match try_heap_array<Item>(most) { None => { return i32(3); }, Some(x) => { x }, };
    let heads = match try_heap_array<usize>(most) { None => { release_heap(items); return i32(3); }, Some(x) => { x }, };
    let End { count, code } = loan_write(items) { |a| loan_write(heads) { |b| read_all(in, array_span(a), array_span(b)) } };
    if (code != i32(0)) { release_heap(items); release_heap(heads); return code; } else { unit };
    let wrote = loan_read(items) { |a| write_all(in, array_span(a), count, out) };
    release_heap(items); release_heap(heads);
    match wrote { None => { i32(2) }, Some(n) => { store(used, n); code }, }
}
