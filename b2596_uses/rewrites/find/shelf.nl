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
