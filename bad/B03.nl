struct Change {
    kind: u8,
    at: usize,
    count: usize,
    saved_at: usize,
    group: u32
}

struct Editor {
    text: HeapArray<u8>,
    used: usize,
    line_starts: HeapArray<usize>,
    line_count: usize,
    history: HeapArray<Change>,
    change_count: usize,
    saved: HeapArray<u8>,
    saved_used: usize,
    group: u32
}

struct LineRange {
    start: usize,
    count: usize
}

struct Position {
    line: usize,
    column: usize
}

sum Refusal {
    OutOfRange,
    HistoryFull,
    NoMemory,
}

sum Edited {
    Changed(usize),
    Refused(Refusal),
}

fn history_limit() -> usize { usize(64) }

fn largest_text() -> usize { usize(1000000) }

fn inserted() -> u8 { u8(1) }

fn deleted() -> u8 { u8(2) }

fn open_editor(text_size: usize, line_limit: usize) -> Option<Editor> {
    match try_heap_array<u8>(text_size) {
        None => { Option<Editor>::None },
        Some(text) => {
            match try_heap_array<usize>(line_limit) {
                None => {
                    release_heap(text);
                    Option<Editor>::None
                },
                Some(line_starts) => { open_history(text, line_starts) },
            }
        },
    }
}

fn open_history(text: HeapArray<u8>, line_starts: HeapArray<usize>) -> Option<Editor> {
    match try_heap_array<Change>(usize(16)) {
        None => {
            release_heap(text);
            release_heap(line_starts);
            Option<Editor>::None
        },
        Some(history) => {
            match try_heap_array<u8>(usize(8)) {
                None => {
                    release_heap(text);
                    release_heap(line_starts);
                    release_heap(history);
                    Option<Editor>::None
                },
                Some(saved) => {
                    Option<Editor>::Some(Editor {
                        text: text,
                        used: usize(0),
                        line_starts: line_starts,
                        line_count: usize(1),
                        history: history,
                        change_count: usize(0),
                        saved: saved,
                        saved_used: usize(0),
                        group: u32(0)
                    })
                },
            }
        },
    }
}

fn close_editor(editor: Editor) -> unit {
    let Editor {
        text, used, line_starts, line_count, history, change_count, saved, saved_used, group
    } = editor;
    release_heap(text);
    release_heap(line_starts);
    release_heap(history);
    release_heap(saved)
}

fn larger_size(now: usize, needed: usize) -> usize {
    if (now <= largest_text() && now * usize(2) >= needed) {
        now * usize(2)
    } else {
        needed
    }
}

fn enlarged_bytes(old: span<read,u8>, size: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(size) {
        None => { Option<HeapArray<u8>>::None },
        Some(fresh) => {
            let copied = loan_write(fresh) { |w|
                let to = array_span(w);
                if (len(old) <= len(to)) {
                    copy_elements(subspan(to, usize(0), len(old)), old);
                    true
                } else {
                    false
                }
            };
            if (copied) {
                Option<HeapArray<u8>>::Some(fresh)
            } else {
                release_heap(fresh);
                Option<HeapArray<u8>>::None
            }
        },
    }
}

fn reserve_text(editor: ref<write,Editor>, extra: usize) -> bool {
    let used = read(editor@used);
    if (used > largest_text() || extra > largest_text()) {
        return false;
    } else {
    };
    let needed = used + extra;
    let size = len(array_span(editor@text));
    if (needed <= size) {
        return true;
    } else {
    };
    match enlarged_bytes(array_span(editor@text), larger_size(size, needed)) {
        None => { false },
        Some(fresh) => {
            release_heap(replace(editor@text, fresh));
            true
        },
    }
}

fn reserve_saved(editor: ref<write,Editor>, extra: usize) -> bool {
    let used = read(editor@saved_used);
    if (used > largest_text() || extra > largest_text()) {
        return false;
    } else {
    };
    let needed = used + extra;
    let size = len(array_span(editor@saved));
    if (needed <= size) {
        return true;
    } else {
    };
    match enlarged_bytes(array_span(editor@saved), larger_size(size, needed)) {
        None => { false },
        Some(fresh) => {
            release_heap(replace(editor@saved, fresh));
            true
        },
    }
}

fn count_breaks(text: span<read,u8>) -> usize {
    loop (i = usize(0), found = usize(0)) {
        if (i < len(text) && found < len(text)) {
            if (read(element(text, i)) == u8(10)) {
                continue(i + usize(1), found + usize(1));
            } else {
                continue(i + usize(1), found);
            }
        } else {
            return found;
        }
    }
}

fn reserve_lines(editor: ref<write,Editor>, extra: usize) -> bool {
    let count = read(editor@line_count);
    if (count > largest_text() || extra > largest_text()) {
        return false;
    } else {
    };
    let needed = count + extra;
    let size = len(array_span(editor@line_starts));
    if (needed <= size) {
        return true;
    } else {
    };
    match try_heap_array<usize>(larger_size(size, needed)) {
        None => { false },
        Some(fresh) => {
            release_heap(replace(editor@line_starts, fresh));
            find_lines(editor);
            true
        },
    }
}

fn find_lines(editor: ref<write,Editor>) -> unit {
    let text = array_span(editor@text);
    let starts = array_span(editor@line_starts);
    let used = read(editor@used);
    if (len(starts) == usize(0)) {
        return unit;
    } else {
    };
    store(element(starts, usize(0)), usize(0));
    let count = loop (i = usize(0), lines = usize(1)) {
        if (i < used && i < len(text)) {
            let next = i + usize(1);
            if (read(element(text, i)) == u8(10) && lines < len(starts)) {
                store(element(starts, lines), next);
                continue(next, lines + usize(1));
            } else {
                continue(next, lines);
            }
        } else {
            break lines;
        }
    };
    store(editor@line_count, count);
}

fn insert_raw(editor: ref<write,Editor>, at: usize, words: span<read,u8>) -> bool {
    if (!reserve_text(editor, len(words)) || !reserve_lines(editor, count_breaks(words))) {
        return false;
    } else {
    };
    let text = array_span(editor@text);
    let used = read(editor@used);
    if (at > used || used > len(text)) {
        return false;
    } else {
    };
    let size = len(words);
    if (size > len(text) - used) {
        return false;
    } else {
    };
    let tail = used - at;
    copy_elements(subspan(text, at + size, tail), subspan(text, at, tail));
    copy_elements(subspan(text, at, size), words);
    store(editor@used, used + size);
    find_lines(editor);
    true
}

fn delete_raw(editor: ref<write,Editor>, at: usize, count: usize) -> bool {
    let text = array_span(editor@text);
    let used = read(editor@used);
    if (at > used || used > len(text)) {
        return false;
    } else {
    };
    if (count > used - at) {
        return false;
    } else {
    };
    let tail = used - at - count;
    copy_elements(subspan(text, at, tail), subspan(text, at + count, tail));
    store(editor@used, used - count);
    find_lines(editor);
    true
}

fn history_room(editor: ref<read,Editor>) -> usize {
    let history = array_span(editor@history);
    let count = read(editor@change_count);
    if (count <= history_limit()) { history_limit() - count } else { usize(0) }
}

fn drop_saved(editor: ref<write,Editor>, count: usize) -> bool {
    let saved = array_span(editor@saved);
    let used = read(editor@saved_used);
    if (count > used || used > len(saved)) {
        return false;
    } else {
    };
    let left = used - count;
    copy_elements(subspan(saved, usize(0), left), subspan(saved, count, left));
    store(editor@saved_used, left);
    let history = array_span(editor@history);
    let changes = read(editor@change_count);
    loop (i = usize(0)) {
        if (i < changes && i < len(history)) {
            let change = element(history, i);
            let saved_at = read(change@saved_at);
            if (read(change@kind) == deleted() && saved_at >= count) {
                store(change@saved_at, saved_at - count);
            } else {
            };
            continue(i + usize(1));
        } else {
            return true;
        }
    }
}

fn drop_oldest_change(editor: ref<write,Editor>) -> bool {
    let history = array_span(editor@history);
    let count = read(editor@change_count);
    if (count == usize(0) || count > len(history)) {
        return false;
    } else {
    };
    let oldest = read(element(history, usize(0)));
    let left = count - usize(1);
    copy_elements(subspan(history, usize(0), left), subspan(history, usize(1), left));
    store(editor@change_count, left);
    if (oldest@kind == deleted()) { drop_saved(editor, oldest@count) } else { true }
}

fn drop_oldest_group(editor: ref<write,Editor>) -> bool {
    let history = array_span(editor@history);
    if (len(history) == usize(0) || read(editor@change_count) == usize(0)) {
        return false;
    } else {
    };
    let group = read(element(history, usize(0)));
    loop () {
        let oldest = read(element(history, usize(0)));
        if (read(editor@change_count) == usize(0) || oldest@group != group@group) {
            return true;
        } else {
        };
        if (drop_oldest_change(editor)) {
            continue();
        } else {
            return false;
        }
    }
}

fn make_history_room(editor: ref<write,Editor>, needed: usize) -> bool {
    loop () {
        if (history_room(editor) >= needed) {
            return true;
        } else {
        };
        if (drop_oldest_group(editor)) {
            continue();
        } else {
            return false;
        }
    }
}

fn record(editor: ref<write,Editor>, change: Change) -> bool {
    let history = array_span(editor@history);
    let count = read(editor@change_count);
    if (count < history_limit()) {
        store(element(history, count), change);
        store(editor@change_count, count + usize(1));
        true
    } else {
        false
    }
}

fn save_bytes(editor: ref<write,Editor>, at: usize, count: usize) -> Option<usize> {
    if (!reserve_saved(editor, count)) {
        return Option<usize>::None;
    } else {
    };
    let text = array_span(editor@text);
    let saved = array_span(editor@saved);
    let used = read(editor@saved_used);
    if (at > len(text) || used > len(saved)) {
        return Option<usize>::None;
    } else {
    };
    if (count > len(text) - at || count > len(saved) - used) {
        return Option<usize>::None;
    } else {
    };
    copy_elements(subspan(saved, used, count), subspan(text, at, count));
    store(editor@saved_used, used + count);
    Option<usize>::Some(used)
}

fn begin_group(editor: ref<write,Editor>) -> unit {
    let group = read(editor@group);
    if (group < u32(4294967295)) {
        store(editor@group, group + u32(1));
    } else {
        store(editor@group, u32(0));
    };
}

fn insert_step(editor: ref<write,Editor>, at: usize, words: span<read,u8>) -> Edited {
    if (at > read(editor@used)) {
        return Edited::Refused(Refusal::OutOfRange);
    } else {
    };
    if (history_room(editor) == usize(0)) {
        return Edited::Refused(Refusal::HistoryFull);
    } else {
    };
    if (!insert_raw(editor, at, words)) {
        return Edited::Refused(Refusal::NoMemory);
    } else {
    };
    let change = Change {
        kind: inserted(),
        at: at,
        count: len(words),
        saved_at: usize(0),
        group: read(editor@group)
    };
    if (record(editor, change)) {
        Edited::Changed(len(words))
    } else {
        Edited::Refused(Refusal::HistoryFull)
    }
}

fn delete_step(editor: ref<write,Editor>, at: usize, count: usize) -> Edited {
    let used = read(editor@used);
    if (at > used) {
        return Edited::Refused(Refusal::OutOfRange);
    } else {
    };
    if (count > used - at) {
        return Edited::Refused(Refusal::OutOfRange);
    } else {
    };
    if (history_room(editor) == usize(0)) {
        return Edited::Refused(Refusal::HistoryFull);
    } else {
    };
    let saved_at = match save_bytes(editor, at, count) {
        None => { return Edited::Refused(Refusal::NoMemory); },
        Some(place) => { place },
    };
    if (!delete_raw(editor, at, count)) {
        return Edited::Refused(Refusal::OutOfRange);
    } else {
    };
    let change = Change {
        kind: deleted(),
        at: at,
        count: count,
        saved_at: saved_at,
        group: read(editor@group)
    };
    if (record(editor, change)) {
        Edited::Changed(count)
    } else {
        Edited::Refused(Refusal::HistoryFull)
    }
}

fn insert_text(editor: ref<write,Editor>, at: usize, words: span<read,u8>) -> Edited {
    if (!make_history_room(editor, usize(1))) {
        return Edited::Refused(Refusal::HistoryFull);
    } else {
    };
    begin_group(editor);
    insert_step(editor, at, words)
}

fn delete_text(editor: ref<write,Editor>, at: usize, count: usize) -> Edited {
    if (!make_history_room(editor, usize(1))) {
        return Edited::Refused(Refusal::HistoryFull);
    } else {
    };
    begin_group(editor);
    delete_step(editor, at, count)
}

fn restore_saved(editor: ref<write,Editor>, change: Change) -> bool {
    match try_heap_array<u8>(change@count) {
        None => { false },
        Some(copy) => {
            let ready = loan_write(copy) { |w|
                let to = array_span(w);
                let saved = array_span(editor@saved);
                if (change@saved_at <= len(saved) && len(to) <= len(saved) - change@saved_at) {
                    copy_elements(to, subspan(saved, change@saved_at, len(to)));
                    true
                } else {
                    false
                }
            };
            let restored = if (ready) {
                loan_read(copy) { |r| insert_raw(editor, change@at, array_span(r)) }
            } else {
                false
            };
            release_heap(copy);
            if (restored) {
                store(editor@saved_used, change@saved_at);
            } else {
            };
            restored
        },
    }
}

fn last_change(editor: ref<read,Editor>) -> Option<Change> {
    let history = array_span(editor@history);
    let count = read(editor@change_count);
    if (count > usize(0) && count <= len(history)) {
        Option<Change>::Some(read(element(history, count - usize(1))))
    } else {
        Option<Change>::None
    }
}

fn undo(editor: ref<write,Editor>) -> bool {
    let group = match last_change(editor) {
        None => { return false; },
        Some(change) => { change@group },
    };
    loop () {
        let change = match last_change(editor) {
            None => { return true; },
            Some(found) => { found },
        };
        if (change@group != group) {
            return true;
        } else {
        };
        let undone = if (change@kind == inserted()) {
            delete_raw(editor, change@at, change@count)
        } else {
            restore_saved(editor, change)
        };
        if (!undone) {
            return false;
        } else {
        };
        let count = read(editor@change_count);
        if (count > usize(0)) {
            store(editor@change_count, count - usize(1));
            continue();
        } else {
            return true;
        }
    }
}

fn matches_at(text: span<read,u8>, at: usize, words: span<read,u8>) -> bool {
    if (at > len(text)) {
        return false;
    } else {
    };
    if (len(words) > len(text) - at) {
        return false;
    } else {
    };
    let here = subspan(text, at, len(words));
    loop (i = usize(0)) {
        if (i < len(words)) {
            if (read(element(here, i)) == read(element(words, i))) {
                continue(i + usize(1));
            } else {
                return false;
            }
        } else {
            return true;
        }
    }
}

fn find(editor: ref<read,Editor>, words: span<read,u8>, from: usize) -> Option<usize> {
    let all = array_span(editor@text);
    let used = read(editor@used);
    if (used > len(all) || len(words) == usize(0)) {
        return Option<usize>::None;
    } else {
    };
    let text = subspan(all, usize(0), used);
    loop (at = from) {
        if (at < len(text)) {
            if (matches_at(text, at, words)) {
                return Option<usize>::Some(at);
            } else {
                continue(at + usize(1));
            }
        } else {
            return Option<usize>::None;
        }
    }
}

fn count_matches(editor: ref<read,Editor>, words: span<read,u8>) -> usize {
    loop (from = usize(0), found = usize(0)) {
        match find(editor, words, from) {
            None => { return found; },
            Some(at) => {
                if (at <= largest_text() && len(words) <= largest_text() && found <= largest_text()) {
                    continue(at + len(words), found + usize(1));
                } else {
                    return found;
                }
            },
        }
    }
}

fn replace_all(editor: ref<write,Editor>, old: span<read,u8>, new: span<read,u8>) -> Edited {
    let expected = count_matches(editor, old);
    if (expected > usize(32) || !make_history_room(editor, expected * usize(2))) {
        return Edited::Refused(Refusal::HistoryFull);
    } else {
    };
    begin_group(editor);
    loop (from = usize(0), done = usize(0)) {
        let at = match find(editor, old, from) {
            None => { return Edited::Changed(done); },
            Some(found) => { found },
        };
        match delete_step(editor, at, len(old)) {
            Refused(why) => { return Edited::Refused(why); },
            Changed(_) => { unit },
        };
        match insert_step(editor, at, new) {
            Refused(why) => { return Edited::Refused(why); },
            Changed(_) => { unit },
        };
        if (at <= largest_text() && len(new) <= largest_text() && done <= largest_text()) {
            continue(at + len(new), done + usize(1));
        } else {
            return Edited::Changed(done);
        }
    }
}

fn line_range(editor: ref<read,Editor>, line: usize) -> Option<LineRange> {
    let starts = array_span(editor@line_starts);
    let count = read(editor@line_count);
    let used = read(editor@used);
    if (line >= count || line >= len(starts)) {
        return Option<LineRange>::None;
    } else {
    };
    let start = read(element(starts, line));
    let next = line + usize(1);
    let end = if (next < count && next < len(starts)) { read(element(starts, next)) } else { used };
    if (start <= end) {
        Option<LineRange>::Some(LineRange { start: start, count: end - start })
    } else {
        Option<LineRange>::None
    }
}

fn position_of(editor: ref<read,Editor>, at: usize) -> Option<Position> {
    if (at > read(editor@used)) {
        return Option<Position>::None;
    } else {
    };
    let starts = array_span(editor@line_starts);
    let count = read(editor@line_count);
    loop (line = usize(0), start = usize(0)) {
        let next = line + usize(1);
        if (next < count && next < len(starts)) {
            let next_start = read(element(starts, next));
            if (next_start <= at) {
                continue(next, next_start);
            } else {
            };
        } else {
        };
        if (start <= at) {
            return Option<Position>::Some(Position { line: line, column: at - start });
        } else {
            return Option<Position>::None;
        }
    }
}

fn delete_line(editor: ref<write,Editor>, line: usize) -> Edited {
    match line_range(editor, line) {
        None => { Edited::Refused(Refusal::OutOfRange) },
        Some(range) => { delete_text(editor, range@start, range@count) },
    }
}

fn insert_line(editor: ref<write,Editor>, line: usize, words: span<read,u8>) -> Edited {
    let at = match line_range(editor, line) {
        None => { return Edited::Refused(Refusal::OutOfRange); },
        Some(range) => { range@start },
    };
    if (!make_history_room(editor, usize(2))) {
        return Edited::Refused(Refusal::HistoryFull);
    } else {
    };
    begin_group(editor);
    let line_break = Array<u8,1>{u8(10)};
    let broken = loan_read(line_break) { |r| insert_step(editor, at, array_span(r)) };
    match broken {
        Refused(why) => { Edited::Refused(why) },
        Changed(_) => { insert_step(editor, at, words) },
    }
}

fn text_is(editor: ref<read,Editor>, wanted: span<read,u8>) -> bool {
    let text = array_span(editor@text);
    if (read(editor@used) == len(wanted)) {
        matches_at(text, usize(0), wanted)
    } else {
        false
    }
}

fn changed_count(result: Edited) -> usize {
    match result {
        Changed(count) => { count },
        Refused(_) => { usize(999999) },
    }
}

fn refusal_code(result: Edited) -> u8 {
    match result {
        Changed(_) => { u8(0) },
        Refused(why) => {
            match why {
                OutOfRange => { u8(1) },
                HistoryFull => { u8(2) },
                NoMemory => { u8(3) },
            }
        },
    }
}

fn text_first() -> Array<u8,17> {
    Array<u8,17>{
        u8(97), u8(108), u8(112), u8(104), u8(97), u8(10), u8(98), u8(101), u8(116), u8(97), u8(10), u8(103),
        u8(97), u8(109), u8(109), u8(97), u8(10)
    }
}
fn text_delta() -> Array<u8,5> {
    Array<u8,5>{
        u8(100), u8(101), u8(108), u8(116), u8(97)
    }
}
fn text_with_delta() -> Array<u8,23> {
    Array<u8,23>{
        u8(97), u8(108), u8(112), u8(104), u8(97), u8(10), u8(100), u8(101), u8(108), u8(116), u8(97), u8(10),
        u8(98), u8(101), u8(116), u8(97), u8(10), u8(103), u8(97), u8(109), u8(109), u8(97), u8(10)
    }
}
fn text_without_beta() -> Array<u8,18> {
    Array<u8,18>{
        u8(97), u8(108), u8(112), u8(104), u8(97), u8(10), u8(100), u8(101), u8(108), u8(116), u8(97), u8(10),
        u8(103), u8(97), u8(109), u8(109), u8(97), u8(10)
    }
}
fn text_replaced() -> Array<u8,23> {
    Array<u8,23>{
        u8(65), u8(65), u8(108), u8(112), u8(104), u8(65), u8(65), u8(10), u8(100), u8(101), u8(108), u8(116),
        u8(65), u8(65), u8(10), u8(103), u8(65), u8(65), u8(109), u8(109), u8(65), u8(65), u8(10)
    }
}
fn word_a() -> Array<u8,1> {
    Array<u8,1>{
        u8(97)
    }
}
fn word_aa() -> Array<u8,2> {
    Array<u8,2>{
        u8(65), u8(65)
    }
}
fn word_mma() -> Array<u8,3> {
    Array<u8,3>{
        u8(109), u8(109), u8(97)
    }
}

fn expect_text(editor: ref<read,Editor>, wanted: span<read,u8>, lines: usize) -> unit {
    let same = text_is(editor, wanted);
    assert(same);
    let count = read(editor@line_count);
    assert(count == lines);
}

fn check_edits(editor: ref<write,Editor>) -> unit {
    let first = text_first();
    let entered = loan_read(first) { |r| insert_text(editor, usize(0), array_span(r)) };
    let entered_count = changed_count(entered);
    assert(entered_count == usize(17));
    loan_read(first) { |r| expect_text(editor, array_span(r), usize(4)) };
    let delta = text_delta();
    let added = loan_read(delta) { |r| insert_line(editor, usize(1), array_span(r)) };
    let added_count = changed_count(added);
    assert(added_count == usize(5));
    let with_delta = text_with_delta();
    loan_read(with_delta) { |r| expect_text(editor, array_span(r), usize(5)) };
    let removed_count = changed_count(delete_line(editor, usize(2)));
    assert(removed_count == usize(5));
    let without_beta = text_without_beta();
    loan_read(without_beta) { |r| expect_text(editor, array_span(r), usize(4)) };
    let outside = refusal_code(delete_text(editor, usize(15), usize(4)));
    assert(outside == u8(1));
}

fn check_search(editor: ref<read,Editor>) -> unit {
    let mma = word_mma();
    let found = loan_read(mma) { |r| find(editor, array_span(r), usize(3)) };
    let at = match found {
        None => { usize(0) },
        Some(place) => { place },
    };
    assert(at == usize(14));
    match position_of(editor, at) {
        None => { assert(false) },
        Some(position) => {
            assert(position@line == usize(2));
            assert(position@column == usize(2))
        },
    };
    let again = loan_read(mma) { |r| find(editor, array_span(r), usize(15)) };
    let missing = match again {
        None => { true },
        Some(_) => { false },
    };
    assert(missing);
}

fn check_replace_and_undo(editor: ref<write,Editor>) -> unit {
    let old = word_a();
    let new = word_aa();
    let result = loan_read(old) { |o|
        loan_read(new) { |n| replace_all(editor, array_span(o), array_span(n)) }
    };
    let replaced = changed_count(result);
    assert(replaced == usize(5));
    let after = text_replaced();
    loan_read(after) { |r| expect_text(editor, array_span(r), usize(4)) };
    let undone_replace = undo(editor);
    assert(undone_replace);
    let without_beta = text_without_beta();
    loan_read(without_beta) { |r| expect_text(editor, array_span(r), usize(4)) };
    let undone_delete = undo(editor);
    assert(undone_delete);
    let with_delta = text_with_delta();
    loan_read(with_delta) { |r| expect_text(editor, array_span(r), usize(5)) };
    let undone_line = undo(editor);
    assert(undone_line);
    let first = text_first();
    loan_read(first) { |r| expect_text(editor, array_span(r), usize(4)) };
    let undone_first = undo(editor);
    assert(undone_first);
    let used = read(editor@used);
    assert(used == usize(0));
    let nothing_left = undo(editor);
    assert(!nothing_left);
}

fn type_letters(editor: ref<write,Editor>, count: usize) -> usize {
    let letter = Array<u8,1>{u8(120)};
    loop (i = usize(0)) {
        if (i < count) {
            let typed = loan_read(letter) { |r| insert_text(editor, usize(0), array_span(r)) };
            match typed {
                Refused(_) => { return i; },
                Changed(_) => { continue(i + usize(1)); },
            }
        } else {
            return i;
        }
    }
}

fn undo_times(editor: ref<write,Editor>, times: usize) -> usize {
    loop (i = usize(0)) {
        if (i < times) {
            if (undo(editor)) { continue(i + usize(1)); } else { return i; }
        } else {
            return i;
        }
    }
}

fn check_full_history(editor: ref<write,Editor>) -> unit {
    let typed = type_letters(editor, usize(70));
    assert(typed == usize(70));
    let kept = read(editor@change_count);
    assert(kept == usize(64));
    let removed = changed_count(delete_text(editor, usize(0), usize(3)));
    assert(removed == usize(3));
    let after_delete = read(editor@used);
    assert(after_delete == usize(67));
    let undone = undo_times(editor, usize(100));
    assert(undone == usize(64));
    let left = read(editor@used);
    assert(left == usize(7));
}

fn check_dropped_delete(editor: ref<write,Editor>) -> unit {
    let first = changed_count(delete_text(editor, usize(0), usize(2)));
    assert(first == usize(2));
    let second = changed_count(delete_text(editor, usize(0), usize(1)));
    assert(second == usize(1));
    let typed = type_letters(editor, usize(63));
    assert(typed == usize(63));
    let saved = read(editor@saved_used);
    assert(saved == usize(1));
    let undone = undo_times(editor, usize(100));
    assert(undone == usize(64));
    let used = read(editor@used);
    assert(used == usize(5));
    let saved_after = read(editor@saved_used);
    assert(saved_after == usize(0));
}

fn main() -> unit {
    match open_editor(usize(8), usize(4)) {
        None => { unit },
        Some(editor) => {
            loan_write(editor) { |w| check_edits(w) };
            loan_read(editor) { |r| check_search(r) };
            loan_write(editor) { |w| check_replace_and_undo(w) };
            loan_write(editor) { |w| check_full_history(w) };
            loan_write(editor) { |w| check_dropped_delete(w) };
            close_editor(editor)
        },
    }
}
