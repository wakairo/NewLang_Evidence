struct List { data: HeapArray<i32>, used: usize }

fn new_list(room: usize) -> Option<List> {
    match try_heap_array<i32>(room) {
        None => { Option<List>::None },
        Some(data) => { Option<List>::Some(List { data: data, used: usize(0) }) },
    }
}

fn grow(l: ref<write,List>) -> bool {
    let room = len(array_span(l@data));
    if (room > usize(100000000)) { return false; } else { };
    match try_heap_array<i32>(room * usize(2) + usize(1)) {
        None => { false },
        Some(bigger) => {
            loan_write(bigger) { |w|
                let old = array_span(l@data);
                let new = array_span(w);
                assert(len(old) <= len(new));
                copy_elements(subspan(new, usize(0), len(old)), old);
            };
            release_heap(replace(l@data, bigger));
            true
        },
    }
}

fn push(l: ref<write,List>, x: i32) -> bool {
    let used = read(l@used);
    let ready = if (used == len(array_span(l@data))) { grow(l) } else { true };
    let items = array_span(l@data);
    if (ready && used < len(items)) {
        store(element(items, used), x);
        store(l@used, used + usize(1));
        true
    } else { false }
}

fn pop(l: ref<write,List>) -> Option<i32> {
    let used = read(l@used);
    let items = array_span(l@data);
    if (used > usize(0) && used <= len(items)) {
        let last = used - usize(1);
        store(l@used, last);
        Option<i32>::Some(read(element(items, last)))
    } else { Option<i32>::None }
}

fn sum(l: ref<read,List>) -> i64 {
    let items = array_span(l@data);
    loop (i = usize(0), total = i64(0)) {
        if (i < read(l@used) && i < len(items)) {
            assert(total > i64(-1000000000000000000) && total < i64(1000000000000000000));
            continue(i + usize(1), total + i64(read(element(items, i))));
        } else { break total; }
    }
}

fn push_range(l: ref<write,List>, count: i32) -> bool {
    loop (i = i32(0)) {
        if (i < count) {
            if (push(l, i)) { continue(i + i32(1)); } else { break false; }
        } else { break true; }
    }
}

fn end_list(l: List) -> unit {
    let List { data, used } = l;
    release_heap(data)
}

fn main() -> unit {
    match new_list(usize(0)) {
        None => { assert(false); },
        Some(l) => {
            let filled = loan_write(l) { |w| push_range(w, i32(100)) };
            assert(filled);
            let total = loan_read(l) { |r| sum(r) };
            assert(total == i64(4950));
            let top = loan_write(l) { |w| match pop(w) { None => { i32(-1) }, Some(x) => { x }, } };
            assert(top == i32(99));
            let more = loan_write(l) { |w| push(w, i32(-7)) };
            assert(more);
            let after = loan_read(l) { |r| sum(r) };
            assert(after == i64(4844));
            end_list(l);
        },
    }
}
