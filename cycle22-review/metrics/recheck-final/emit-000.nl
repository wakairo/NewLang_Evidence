struct Change { kind: u8, at: usize, size: usize, kept_at: usize, group: u32 }

struct Editor {
    text: HeapArray<u8>,
    used: usize,
    kept: HeapArray<u8>,
    kept_used: usize,
    changes: HeapArray<Change>,
    change_count: usize,
    group: u32
}

struct Argument { value: usize, next: usize }

sum Outcome { Applied, Rejected, NoMemory, }

fn kind_insert() -> u8 { u8(1) }
fn kind_delete() -> u8 { u8(2) }
fn size_limit() -> usize { usize(1000000) }

fn wanted_size(need: usize) -> usize {
    if (need <= usize(2000000)) { need + need / usize(2) + usize(8) } else { need }
}

fn reserve_text(editor: ref<write,Editor>, need: usize) -> bool {
    let used = read(editor@used);
    if (need <= len(array_span(editor@text))) {
        return true;
    } else { };
    match try_heap_array<u8>(wanted_size(need)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(editor@text);
                if (used <= len(from) && used <= len(to)) {
                    copy_elements(subspan(to, usize(0), used), subspan(from, usize(0), used));
                    true
                } else { false }
            };
            if (copied) {
                release_heap(replace(editor@text, bigger));
            } else {
                release_heap(bigger);
            };
            copied
        },
    }
}

fn reserve_kept(editor: ref<write,Editor>, need: usize) -> bool {
    let used = read(editor@kept_used);
    if (need <= len(array_span(editor@kept))) {
        return true;
    } else { };
    match try_heap_array<u8>(wanted_size(need)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(editor@kept);
                if (used <= len(from) && used <= len(to)) {
                    copy_elements(subspan(to, usize(0), used), subspan(from, usize(0), used));
                    true
                } else { false }
            };
            if (copied) {
                release_heap(replace(editor@kept, bigger));
            } else {
                release_heap(bigger);
            };
            copied
        },
    }
}

fn reserve_change(editor: ref<write,Editor>) -> bool {
    let count = read(editor@change_count);
    let size = len(array_span(editor@changes));
    if (count < size) {
        return true;
    } else { };
    if (size > size_limit()) {
        return false;
    } else { };
    match try_heap_array<Change>(wanted_size(size)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(editor@changes);
                if (len(from) < len(to)) {
                    copy_elements(subspan(to, usize(0), len(from)), from);
                    true
                } else { false }
            };
            if (copied) {
                release_heap(replace(editor@changes, bigger));
            } else {
                release_heap(bigger);
            };
            copied
        },
    }
}

fn note_change(editor: ref<write,Editor>, change: Change) -> bool {
    if (!reserve_change(editor)) {
        return false;
    } else { };
    let count = read(editor@change_count);
    let changes = array_span(editor@changes);
    if (count < len(changes)) {
        store(element(changes, count), change);
        store(editor@change_count, count + usize(1));
        true
    } else { false }
}

fn open_gap(editor: ref<write,Editor>, at: usize, size: usize) -> bool {
    let used = read(editor@used);
    if (at > used || used > size_limit() || size > size_limit()) {
        return false;
    } else { };
    let total = used + size;
    if (!reserve_text(editor, total)) {
        return false;
    } else { };
    let cells = array_span(editor@text);
    if (total <= len(cells)) {
        let after = used - at;
        copy_elements(subspan(cells, at + size, after), subspan(cells, at, after));
        store(editor@used, total);
        true
    } else { false }
}

fn close_gap(editor: ref<write,Editor>, at: usize, size: usize) -> bool {
    let used = read(editor@used);
    let cells = array_span(editor@text);
    if (used <= len(cells) && at <= used && size <= used - at) {
        let from = at + size;
        let after = used - from;
        copy_elements(subspan(cells, at, after), subspan(cells, from, after));
        store(editor@used, used - size);
        true
    } else { false }
}

fn put_text(editor: ref<write,Editor>, at: usize, bytes: span<read,u8>) -> bool {
    if (open_gap(editor, at, len(bytes))) {
        let cells = array_span(editor@text);
        if (at <= len(cells) && len(bytes) <= len(cells) - at) {
            copy_elements(subspan(cells, at, len(bytes)), bytes);
            true
        } else { false }
    } else { false }
}

fn insert(editor: ref<write,Editor>, at: usize, bytes: span<read,u8>) -> Outcome {
    if (at > read(editor@used)) {
        return Outcome::Rejected;
    } else { };
    let group = read(editor@group);
    let change = Change { kind: kind_insert(), at: at, size: len(bytes), kept_at: usize(0), group: group };
    if (put_text(editor, at, bytes) && note_change(editor, change)) {
        Outcome::Applied
    } else { Outcome::NoMemory }
}

fn keep_text(editor: ref<write,Editor>, at: usize, size: usize) -> Option<usize> {
    let kept_used = read(editor@kept_used);
    if (kept_used > size_limit() || size > size_limit()) {
        return Option<usize>::None;
    } else { };
    if (!reserve_kept(editor, kept_used + size)) {
        return Option<usize>::None;
    } else { };
    let kept = array_span(editor@kept);
    let cells = array_span(editor@text);
    if (at <= len(cells) && kept_used <= len(kept)) {
        if (size <= len(cells) - at && size <= len(kept) - kept_used) {
            copy_elements(subspan(kept, kept_used, size), subspan(cells, at, size));
            store(editor@kept_used, kept_used + size);
            Option<usize>::Some(kept_used)
        } else { Option<usize>::None }
    } else { Option<usize>::None }
}

fn erase(editor: ref<write,Editor>, at: usize, size: usize) -> Outcome {
    let used = read(editor@used);
    if (at > used || size > used - at) {
        return Outcome::Rejected;
    } else { };
    let group = read(editor@group);
    match keep_text(editor, at, size) {
        None => { Outcome::NoMemory },
        Some(kept_at) => {
            let change = Change { kind: kind_delete(), at: at, size: size, kept_at: kept_at, group: group };
            if (close_gap(editor, at, size) && note_change(editor, change)) {
                Outcome::Applied
            } else { Outcome::NoMemory }
        },
    }
}

fn put_back(editor: ref<write,Editor>, change: Change) -> bool {
    if (!open_gap(editor, change@at, change@size)) {
        return false;
    } else { };
    let kept = array_span(editor@kept);
    let cells = array_span(editor@text);
    if (change@at <= len(cells) && change@kept_at <= len(kept)) {
        if (change@size <= len(cells) - change@at && change@size <= len(kept) - change@kept_at) {
            copy_elements(
                subspan(cells, change@at, change@size),
                subspan(kept, change@kept_at, change@size)
            );
            store(editor@kept_used, change@kept_at);
            true
        } else { false }
    } else { false }
}

fn last_change(editor: ref<read,Editor>) -> Option<Change> {
    let count = read(editor@change_count);
    let changes = array_span(editor@changes);
    if (count > usize(0) && count <= len(changes)) {
        Option<Change>::Some(read(element(changes, count - usize(1))))
    } else { Option<Change>::None }
}

fn undo_one(editor: ref<write,Editor>, change: Change) -> bool {
    let count = read(editor@change_count);
    if (count == usize(0)) {
        return false;
    } else { };
    store(editor@change_count, count - usize(1));
    if (change@kind == kind_insert()) {
        close_gap(editor, change@at, change@size)
    } else {
        put_back(editor, change)
    }
}

fn undo(editor: ref<write,Editor>) -> Outcome {
    let first = match last_change(editor) {
        None => { return Outcome::Rejected; },
        Some(c) => { c },
    };
    loop () {
        match last_change(editor) {
            None => { break Outcome::Applied; },
            Some(change) => {
                if (change@group != first@group) {
                    break Outcome::Applied;
                } else {
                    if (undo_one(editor, change)) { continue(); } else { break Outcome::NoMemory; }
                }
            },
        }
    }
}

fn starts_with(text: span<read,u8>, pattern: span<read,u8>) -> bool {
    if (len(pattern) > len(text)) {
        return false;
    } else { };
    loop (i = usize(0)) {
        if (i < len(pattern)) {
            if (read(element(text, i)) == read(element(pattern, i))) {
                continue(i + usize(1));
            } else { break false; }
        } else { break true; }
    }
}

fn find_from(editor: ref<read,Editor>, pattern: span<read,u8>, start: usize) -> Option<usize> {
    let used = read(editor@used);
    let cells = array_span(editor@text);
    if (used > len(cells)) {
        return Option<usize>::None;
    } else { };
    loop (at = start) {
        if (at < used) {
            if (starts_with(subspan(cells, at, used - at), pattern)) {
                break Option<usize>::Some(at);
            } else { continue(at + usize(1)); }
        } else { break Option<usize>::None; }
    }
}

fn replace_text(editor: ref<write,Editor>, old: span<read,u8>, new: span<read,u8>) -> Outcome {
    if (len(old) == usize(0) || len(new) > size_limit()) {
        return Outcome::Rejected;
    } else { };
    loop (from = usize(0), found = false) {
        match find_from(editor, old, from) {
            None => { if (found) { break Outcome::Applied; } else { break Outcome::Rejected; } },
            Some(at) => {
                match erase(editor, at, len(old)) {
                    Rejected => { break Outcome::Rejected; },
                    NoMemory => { break Outcome::NoMemory; },
                    Applied => {
                        match insert(editor, at, new) {
                            Rejected => { break Outcome::Rejected; },
                            NoMemory => { break Outcome::NoMemory; },
                            Applied => {
                                if (len(new) <= size_limit()) {
                                    continue(at + len(new), true);
                                } else { break Outcome::NoMemory; }
                            },
                        }
                    },
                }
            },
        }
    }
}

fn count_lines(editor: ref<read,Editor>) -> usize {
    let used = read(editor@used);
    let cells = array_span(editor@text);
    loop (i = usize(0), lines = usize(1)) {
        if (i < used && i < len(cells)) {
            if (read(element(cells, i)) == u8(10)) {
                assert(lines <= i + usize(1));
                continue(i + usize(1), lines + usize(1));
            } else { continue(i + usize(1), lines); }
        } else { break lines; }
    }
}

fn parse_argument(line: span<read,u8>, start: usize) -> Option<Argument> {
    loop (i = start, value = usize(0), any = false) {
        let b = if (i < len(line)) { read(element(line, i)) } else { u8(32) };
        if (u8(48) <= b && b <= u8(57) && i < len(line)) {
            if (value > usize(100000)) {
                break Option<Argument>::None;
            } else {
                continue(i + usize(1), value * usize(10) + usize(b - u8(48)), true);
            }
        } else {
            if (any && b == u8(32)) {
                let next = if (i < len(line)) { i + usize(1) } else { i };
                break Option<Argument>::Some(Argument { value: value, next: next });
            } else { break Option<Argument>::None; }
        }
    }
}

fn find_byte(line: span<read,u8>, start: usize, wanted: u8) -> usize {
    loop (i = start) {
        if (i < len(line)) {
            if (read(element(line, i)) == wanted) { break i; } else { continue(i + usize(1)); }
        } else { break i; }
    }
}

fn run_insert(editor: ref<write,Editor>, line: span<read,u8>) -> Outcome {
    match parse_argument(line, usize(2)) {
        None => { Outcome::Rejected },
        Some(place) => {
            if (place@next <= len(line)) {
                insert(editor, place@value, subspan(line, place@next, len(line) - place@next))
            } else { Outcome::Rejected }
        },
    }
}

fn run_delete(editor: ref<write,Editor>, line: span<read,u8>) -> Outcome {
    match parse_argument(line, usize(2)) {
        None => { Outcome::Rejected },
        Some(place) => {
            match parse_argument(line, place@next) {
                None => { Outcome::Rejected },
                Some(size) => { erase(editor, place@value, size@value) },
            }
        },
    }
}

fn run_replace(editor: ref<write,Editor>, line: span<read,u8>) -> Outcome {
    let middle = find_byte(line, usize(2), u8(47));
    if (middle < len(line) && middle >= usize(2)) {
        let old = subspan(line, usize(2), middle - usize(2));
        let new_start = middle + usize(1);
        replace_text(editor, old, subspan(line, new_start, len(line) - new_start))
    } else { Outcome::Rejected }
}

fn next_group(editor: ref<write,Editor>) -> unit {
    let group = read(editor@group);
    if (group < u32(4294967295)) { store(editor@group, group + u32(1)); } else { }
}

fn run_command(editor: ref<write,Editor>, line: span<read,u8>) -> Outcome {
    if (len(line) == usize(0)) {
        return Outcome::Applied;
    } else { };
    let name = read(element(line, usize(0)));
    if (name == u8(85) && len(line) == usize(1)) {
        return undo(editor);
    } else { };
    if (len(line) < usize(3)) {
        return Outcome::Rejected;
    } else { };
    next_group(editor);
    if (name == u8(73)) {
        run_insert(editor, line)
    } else {
        if (name == u8(68)) {
            run_delete(editor, line)
        } else {
            if (name == u8(82)) { run_replace(editor, line) } else { Outcome::Rejected }
        }
    }
}

fn run_commands(editor: ref<write,Editor>, commands: span<read,u8>) -> i32 {
    loop (at = usize(0), refused = i32(0)) {
        if (at < len(commands)) {
            let end = find_byte(commands, at, u8(10));
            assert(at <= end && end <= len(commands));
            match run_command(editor, subspan(commands, at, end - at)) {
                NoMemory => { break i32(-1); },
                Applied => {
                    if (end < len(commands)) { continue(end + usize(1), refused); } else { break refused; }
                },
                Rejected => {
                    let more = if (refused < i32(1000000)) { refused + i32(1) } else { refused };
                    if (end < len(commands)) { continue(end + usize(1), more); } else { break more; }
                },
            }
        } else { break refused; }
    }
}

fn new_editor() -> Option<Editor> {
    let text = match try_heap_array<u8>(usize(0)) {
        None => { return Option<Editor>::None; },
        Some(b) => { b },
    };
    let kept = match try_heap_array<u8>(usize(0)) {
        None => {
            release_heap(text);
            return Option<Editor>::None;
        },
        Some(b) => { b },
    };
    match try_heap_array<Change>(usize(0)) {
        None => {
            release_heap(kept);
            release_heap(text);
            Option<Editor>::None
        },
        Some(changes) => {
            Option<Editor>::Some(Editor {
                text: text,
                used: usize(0),
                kept: kept,
                kept_used: usize(0),
                changes: changes,
                change_count: usize(0),
                group: u32(0),
            })
        },
    }
}

fn end_editor(editor: Editor) -> unit {
    let Editor { text, used, kept, kept_used, changes, change_count, group } = editor;
    release_heap(changes);
    release_heap(kept);
    release_heap(text)
}

fn copy_out(editor: ref<read,Editor>, out: span<write,u8>) -> i32 {
    let used = read(editor@used);
    let cells = array_span(editor@text);
    if (used <= len(cells) && used <= len(out) && used <= usize(2000000)) {
        copy_elements(subspan(out, usize(0), used), subspan(cells, usize(0), used));
        i32(used)
    } else { i32(-2) }
}

export(c) fn run_edits(
    nonnull initial: span<read,u8>,
    nonnull commands: span<read,u8>,
    nonnull out: span<write,u8>,
    nonnull lines: ref<write,usize>,
    nonnull refused: ref<write,i32>
) -> i32 {
    store(lines, usize(0));
    store(refused, i32(0));
    match new_editor() {
        None => { i32(-1) },
        Some(editor) => {
            let failures = loan_write(editor) { |e|
                if (put_text(e, usize(0), initial)) { run_commands(e, commands) } else { i32(-1) }
            };
            let size = if (failures < i32(0)) {
                i32(-1)
            } else {
                store(lines, loan_read(editor) { |e| count_lines(e) });
                store(refused, failures);
                loan_read(editor) { |e| copy_out(e, out) }
            };
            end_editor(editor);
            size
        },
    }
}
