struct Buffer { data: HeapArray<u8>, used: usize }
struct Edit { kind: u8, at: usize, removed_start: usize, removed_size: usize, added_size: usize }
struct Editor { text: HeapArray<u8>, text_used: usize, edits: HeapArray<Edit>, edit_count: usize, saved: HeapArray<u8>, saved_used: usize }
struct Summary { lines: usize, bytes: usize, undone: usize, refused: usize }

sum Command {
    Insert(usize),
    Delete(Span),
    ReplaceAll,
    Undo,
}
struct Span { at: usize, size: usize }

fn edit_kind() -> u8 {
    u8(1)
}

fn new_editor(text_room: usize, edit_room: usize) -> Option<Editor> {
    match try_heap_array<u8>(text_room) {
        None => { Option<Editor>::None },
        Some(text) => {
            match try_heap_array<Edit>(edit_room) {
                None => { release_heap(text); Option<Editor>::None },
                Some(edits) => {
                    match try_heap_array<u8>(text_room) {
                        None => { release_heap(edits); release_heap(text); Option<Editor>::None },
                        Some(saved) => {
                            Option<Editor>::Some(Editor {
                                text: text,
                                text_used: usize(0),
                                edits: edits,
                                edit_count: usize(0),
                                saved: saved,
                                saved_used: usize(0)
                            })
                        },
                    }
                },
            }
        },
    }
}

fn end_editor(e: Editor) -> unit {
    let Editor { text, text_used, edits, edit_count, saved, saved_used } = e;
    release_heap(saved);
    release_heap(edits);
    release_heap(text);
}

fn copy_prefix(to: span<write,u8>, from: span<read,u8>) -> bool {
    if (len(from) <= len(to)) {
        copy_elements(subspan(to, usize(0), len(from)), from);
        true
    } else { false }
}

fn reserve_text(e: ref<write,Editor>, need: usize) -> bool {
    if (need <= len(array_span(e@text))) { return true; } else { };
    if (need > usize(10000000)) { return false; } else { };
    match try_heap_array<u8>(need * usize(2)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w| copy_prefix(array_span(w), array_span(e@text)) };
            if (copied) {
                release_heap(replace(e@text, bigger));
                true
            } else { release_heap(bigger); false }
        },
    }
}

fn reserve_saved(e: ref<write,Editor>, need: usize) -> bool {
    if (need <= len(array_span(e@saved))) { return true; } else { };
    if (need > usize(10000000)) { return false; } else { };
    match try_heap_array<u8>(need * usize(2)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w| copy_prefix(array_span(w), array_span(e@saved)) };
            if (copied) {
                release_heap(replace(e@saved, bigger));
                true
            } else { release_heap(bigger); false }
        },
    }
}

fn save_removed(e: ref<write,Editor>, at: usize, size: usize) -> Option<usize> {
    let start = read(e@saved_used);
    if (start > usize(1000000) || size > usize(1000000)) { return Option<usize>::None; } else { };
    if (!reserve_saved(e, start + size)) { return Option<usize>::None; } else { };
    let text = array_span(e@text);
    let saved = array_span(e@saved);
    if (at > len(text) || size > len(text) - at) { return Option<usize>::None; } else { };
    if (start > len(saved) || size > len(saved) - start) { return Option<usize>::None; } else { };
    copy_elements(subspan(saved, start, size), subspan(text, at, size));
    store(e@saved_used, start + size);
    Option<usize>::Some(start)
}

fn splice(e: ref<write,Editor>, at: usize, size: usize, added: span<read,u8>) -> bool {
    let used = read(e@text_used);
    if (used > usize(1000000) || len(added) > usize(1000000)) { return false; } else { };
    if (at > used || size > used - at) { return false; } else { };
    let kept = used - size;
    let next_used = kept + len(added);
    let text = array_span(e@text);
    if (!reserve_text(e, next_used)) { return false; } else { };
    assert(used <= len(text) && next_used <= len(text));
    let tail_from = at + size;
    let tail_size = used - tail_from;
    let tail_to = at + len(added);
    assert(tail_to <= len(text) && tail_size <= len(text) - tail_to);
    copy_elements(subspan(text, tail_to, tail_size), subspan(text, tail_from, tail_size));
    copy_elements(subspan(text, at, len(added)), added);
    store(e@text_used, next_used);
    true
}

fn remember(e: ref<write,Editor>, edit: Edit) -> bool {
    let edits = array_span(e@edits);
    let count = read(e@edit_count);
    if (count < len(edits)) {
        store(element(edits, count), edit);
        store(e@edit_count, count + usize(1));
        true
    } else { false }
}

fn change(e: ref<write,Editor>, at: usize, size: usize, added: span<read,u8>) -> bool {
    let used = read(e@text_used);
    if (at > used || size > used - at) { return false; } else { };
    if (read(e@edit_count) >= len(array_span(e@edits))) { return false; } else { };
    let start = match save_removed(e, at, size) {
        None => { return false; },
        Some(s) => { s },
    };
    if (!splice(e, at, size, added)) { return false; } else { };
    remember(e, Edit {
        kind: edit_kind(),
        at: at,
        removed_start: start,
        removed_size: size,
        added_size: len(added)
    })
}

fn copy_saved(e: ref<read,Editor>, start: usize, out: span<write,u8>) -> bool {
    let saved = array_span(e@saved);
    let size = len(out);
    if (start <= len(saved) && size <= len(saved) - start) {
        copy_elements(out, subspan(saved, start, size));
        true
    } else { false }
}

fn undo(e: ref<write,Editor>) -> bool {
    let count = read(e@edit_count);
    if (count == usize(0)) { return false; } else { };
    let last = count - usize(1);
    let edits = array_span(e@edits);
    assert(last < len(edits));
    let edit = read(element(edits, last));
    match try_heap_array<u8>(edit@removed_size) {
        None => { false },
        Some(old) => {
            let copied = loan_write(old) { |w| copy_saved(e, edit@removed_start, array_span(w)) };
            let restored = if (copied) {
                loan_read(old) { |r| splice(e, edit@at, edit@added_size, array_span(r)) }
            } else { false };
            release_heap(old);
            if (restored) {
                store(e@edit_count, last);
                store(e@saved_used, edit@removed_start);
            } else { };
            restored
        },
    }
}

fn starts_with(text: span<read,u8>, at: usize, word: span<read,u8>) -> bool {
    if (at > len(text) || len(word) > len(text) - at) { return false; } else { };
    let part = subspan(text, at, len(word));
    loop (i = usize(0)) {
        if (i < len(word) && i < len(part)) {
            if (read(element(part, i)) == read(element(word, i))) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn find_from(text: span<read,u8>, from: usize, word: span<read,u8>) -> Option<usize> {
    loop (at = from) {
        if (at < len(text)) {
            if (starts_with(text, at, word)) { break Option<usize>::Some(at); } else { continue(at + usize(1)); }
        } else { break Option<usize>::None; }
    }
}

fn find_in(e: ref<read,Editor>, from: usize, word: span<read,u8>) -> Option<usize> {
    let text = array_span(e@text);
    let used = read(e@text_used);
    if (used <= len(text) && len(word) > usize(0)) {
        find_from(subspan(text, usize(0), used), from, word)
    } else { Option<usize>::None }
}

fn replace_all(e: ref<write,Editor>, word: span<read,u8>, by: span<read,u8>) -> usize {
    loop (from = usize(0), count = usize(0)) {
        match find_in(e, from, word) {
            None => { break count; },
            Some(at) => {
                if (!change(e, at, len(word), by)) { break count; } else { };
                assert(count < usize(1000000) && at <= usize(1000000) && len(by) <= usize(1000000));
                continue(at + len(by), count + usize(1));
            },
        }
    }
}

fn count_lines(text: span<read,u8>) -> usize {
    loop (i = usize(0), lines = usize(0)) {
        if (i < len(text)) {
            assert(lines <= i);
            let ends = read(element(text, i)) == u8(10);
            continue(i + usize(1), if (ends) { lines + usize(1) } else { lines });
        } else { break lines; }
    }
}

fn line_total(e: ref<read,Editor>) -> usize {
    let text = array_span(e@text);
    let used = read(e@text_used);
    if (used <= len(text)) { count_lines(subspan(text, usize(0), used)) } else { usize(0) }
}

fn run_command(e: ref<write,Editor>, command: Command, words: span<read,u8>, by: span<read,u8>) -> bool {
    match command {
        Insert(at) => { change(e, at, usize(0), words) },
        Delete(part) => { change(e, part@at, part@size, subspan(words, usize(0), usize(0))) },
        ReplaceAll => { replace_all(e, words, by) > usize(0) },
        Undo => { undo(e) },
    }
}

fn text_is(e: ref<read,Editor>, want: span<read,u8>) -> bool {
    let text = array_span(e@text);
    let used = read(e@text_used);
    used == len(want) && starts_with(text, usize(0), want)
}

fn undo_all(e: ref<write,Editor>) -> usize {
    loop (count = usize(0)) {
        if (undo(e)) {
            assert(count < usize(1000000));
            continue(count + usize(1));
        } else { break count; }
    }
}

fn play(e: ref<write,Editor>) -> Summary {
    let song = Array<u8,26>{
        u8(111), u8(110), u8(101), u8(32), u8(116), u8(119), u8(111), u8(32), u8(116), u8(104), u8(114), u8(101), u8(101), u8(10), u8(116), u8(119),
        u8(111), u8(32), u8(116), u8(119), u8(111), u8(32), u8(111), u8(110), u8(101), u8(10)
    };
    let word = Array<u8,3>{u8(116), u8(119), u8(111)};
    let by = Array<u8,5>{u8(115), u8(101), u8(118), u8(101), u8(110)};
    let title = Array<u8,9>{u8(67), u8(111), u8(117), u8(110), u8(116), u8(105), u8(110), u8(103), u8(10)};
    let commands = Array<Command,6>{
        Command::Insert(usize(0)),
        Command::ReplaceAll,
        Command::Delete(Span { at: usize(0), size: usize(4) }),
        Command::Delete(Span { at: usize(500), size: usize(1) }),
        Command::Undo,
        Command::Undo
    };
    let first = loan_read(song) { |s| run_command(e, Command::Insert(usize(0)), array_span(s), array_span(s)) };
    assert(first);
    let refused = loan_read(commands) { |c|
        loan_read(title) { |t|
            loan_read(word) { |w|
                loan_read(by) { |b|
                    let all = array_span(c);
                    loop (i = usize(0), refused = usize(0)) {
                        if (i < len(all)) {
                            let command = read(element(all, i));
                            let words = array_span(w);
                            let ok = match command {
                                Insert(at) => { run_command(e, command, array_span(t), words) },
                                Delete(part) => { run_command(e, command, words, words) },
                                ReplaceAll => { run_command(e, command, words, array_span(b)) },
                                Undo => { run_command(e, command, words, words) },
                            };
                            assert(refused <= i);
                            continue(i + usize(1), if (ok) { refused } else { refused + usize(1) });
                        } else { break refused; }
                    }
                }
            }
        }
    };
    let lines = line_total(e);
    let bytes = read(e@text_used);
    let want = Array<u8,39>{
        u8(67), u8(111), u8(117), u8(110), u8(116), u8(105), u8(110), u8(103), u8(10), u8(111), u8(110), u8(101), u8(32), u8(115), u8(101), u8(118),
        u8(101), u8(110), u8(32), u8(116), u8(104), u8(114), u8(101), u8(101), u8(10), u8(115), u8(101), u8(118), u8(101), u8(110), u8(32), u8(116),
        u8(119), u8(111), u8(32), u8(111), u8(110), u8(101), u8(10)
    };
    let middle = loan_read(want) { |r| text_is(e, array_span(r)) };
    assert(middle);
    let undone = undo_all(e);
    Summary { lines: lines, bytes: bytes, undone: undone, refused: refused }
}

fn main() -> unit {
    match new_editor(usize(8), usize(16)) {
        None => { assert(false); },
        Some(e) => {
            let summary = loan_write(e) { |w| play(w) };
            assert(summary@lines == usize(3));
            assert(summary@bytes == usize(39));
            assert(summary@undone == usize(4));
            assert(summary@refused == usize(1));
            assert(e@text_used == usize(0));
            assert(e@saved_used == usize(0));
            end_editor(e);
        },
    }
}
