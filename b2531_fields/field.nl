extern(c) type counter;
unchecked extern(c) fn counter_total(s: ref<read,counter>) -> usize;
unchecked extern(c) fn counter_room(s: ref<read,counter>) -> usize;
unchecked extern(c) fn counter_key(s: ref<read,counter>) -> u32;
unchecked extern(c) fn counter_closed(s: ref<read,counter>) -> bool;
unchecked extern(c) fn counter_set_total(s: ref<write,counter>, v: usize) -> unit;
unchecked extern(c) fn counter_set_room(s: ref<write,counter>, v: usize) -> unit;

// a field read for every element
export(c) fn read_inside(nonnull s: ref<read,counter>, nonnull text: span<read,u8>) -> usize {
    let n = len(text);
    loop (i = usize(0), found = usize(0)) {
        if (i < n) {
            let same = u32(read(element(text, i))) == counter_key(s);
            assert(found <= i);
            if (same) { continue(i + usize(1), found + usize(1)); } else { continue(i + usize(1), found); }
        } else { return found; }
    }
}
// the field read once, before the loop
export(c) fn read_outside(nonnull s: ref<read,counter>, nonnull text: span<read,u8>) -> usize {
    let n = len(text); let key = counter_key(s);
    loop (i = usize(0), found = usize(0)) {
        if (i < n) {
            let same = u32(read(element(text, i))) == key;
            assert(found <= i);
            if (same) { continue(i + usize(1), found + usize(1)); } else { continue(i + usize(1), found); }
        } else { return found; }
    }
}
// a field read and written for every element
export(c) fn write_inside(nonnull s: ref<write,counter>, nonnull text: span<read,u8>) -> unit {
    let n = len(text);
    loop (i = usize(0)) {
        if (i < n) {
            let old = counter_total(s);
            assert(old <= usize(9223372036854775807));
            counter_set_total(s, old + usize(read(element(text, i))));
            continue(i + usize(1));
        } else { return unit; }
    }
}
// read once before and written once after
export(c) fn write_outside(nonnull s: ref<write,counter>, nonnull text: span<read,u8>) -> unit {
    let n = len(text); let start = counter_total(s);
    loop (i = usize(0), sum = start) {
        if (i < n) {
            assert(sum <= usize(9223372036854775807));
            continue(i + usize(1), sum + usize(read(element(text, i))));
        } else { counter_set_total(s, sum); return unit; }
    }
}
// no loop: called by C for every item. 3 fields read, 2 written
export(c) fn grant(nonnull s: ref<write,counter>, n: usize) -> bool {
    if (counter_closed(s)) { return false; } else { unit };
    let room = counter_room(s); let total = counter_total(s);
    if (n <= room) {
        assert(total <= usize(9223372036854775807));
        assert(n <= usize(9223372036854775807));
        counter_set_room(s, room - n);
        counter_set_total(s, total + n);
        true
    } else { false }
}
