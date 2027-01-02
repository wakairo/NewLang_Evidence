struct Edit { at: usize, added: usize, removed: usize, saved: usize }
struct Range { start: usize, size: usize }

struct Document {
    text: HeapArray<u8>,
    size: usize,
    lines: HeapArray<usize>,
    line_count: usize,
    edits: HeapArray<Edit>,
    edit_count: usize,
    saved: HeapArray<u8>,
    saved_size: usize,
}

sum EditError { BadRange(usize), NoMemory, HistoryFull, NothingToUndo, }

fn open_document(edits: usize, saved: usize) -> Option<Document> {
    let text = match try_heap_array<u8>(usize(16)) {
        None => { return Option<Document>::None; },
        Some(b) => { b },
    };
    let lines = match try_heap_array<usize>(usize(4)) {
        None => {
            release_heap(text);
            return Option<Document>::None;
        },
        Some(b) => { b },
    };
    let edit_table = match try_heap_array<Edit>(edits) {
        None => {
            release_heap(text);
            release_heap(lines);
            return Option<Document>::None;
        },
        Some(b) => { b },
    };
    match try_heap_array<u8>(saved) {
        None => {
            release_heap(text);
            release_heap(lines);
            release_heap(edit_table);
            Option<Document>::None
        },
        Some(saved_text) => {
            Option<Document>::Some(Document {
                text: text,
                size: usize(0),
                lines: lines,
                line_count: usize(0),
                edits: edit_table,
                edit_count: usize(0),
                saved: saved_text,
                saved_size: usize(0),
            })
        },
    }
}

fn close_document(d: Document) -> unit {
    let Document { text, size, lines, line_count, edits, edit_count, saved, saved_size } = d;
    release_heap(text);
    release_heap(lines);
    release_heap(edits);
    release_heap(saved)
}

fn grow_text(d: ref<write,Document>, need: usize) -> bool {
    if (need <= len(array_span(d@text))) {
        return true;
    } else { };
    if (need > usize(100000000)) {
        return false;
    } else { };
    match try_heap_array<u8>(need * usize(2)) {
        None => { false },
        Some(bigger) => {
            let fits = loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(d@text);
                if (len(from) <= len(to)) {
                    copy_elements(subspan(to, usize(0), len(from)), from);
                    true
                } else {
                    false
                }
            };
            if (fits) {
                release_heap(replace(d@text, bigger));
                true
            } else {
                release_heap(bigger);
                false
            }
        },
    }
}

fn splice(d: ref<write,Document>, at: usize, removed: usize, piece: span<read,u8>) -> Option<EditError> {
    let size = read(d@size);
    if (at > size || removed > size - at) {
        return Option<EditError>::Some(EditError::BadRange(at));
    } else { };
    let kept = size - removed;
    if (kept > usize(50000000) || len(piece) > usize(50000000)) {
        return Option<EditError>::Some(EditError::NoMemory);
    } else { };
    let after = kept + len(piece);
    if (!grow_text(d, after)) {
        return Option<EditError>::Some(EditError::NoMemory);
    } else { };
    let text = array_span(d@text);
    if (size > len(text) || after > len(text)) {
        return Option<EditError>::Some(EditError::NoMemory);
    } else { };
    let tail = kept - at;
    copy_elements(subspan(text, at + len(piece), tail), subspan(text, at + removed, tail));
    copy_elements(subspan(text, at, len(piece)), piece);
    store(d@size, after);
    Option<EditError>::None
}

fn splice_saved(d: ref<write,Document>, at: usize, removed: usize, from: usize, count: usize) -> Option<EditError> {
    let sv = array_span(d@saved);
    if (from > len(sv) || count > len(sv) - from) { return Option<EditError>::Some(EditError::NoMemory); } else { };
    let piece = subspan(sv, from, count);
    let size = read(d@size);
    if (at > size || removed > size - at) {
        return Option<EditError>::Some(EditError::BadRange(at));
    } else { };
    let kept = size - removed;
    if (kept > usize(50000000) || len(piece) > usize(50000000)) {
        return Option<EditError>::Some(EditError::NoMemory);
    } else { };
    let after = kept + len(piece);
    if (!grow_text(d, after)) {
        return Option<EditError>::Some(EditError::NoMemory);
    } else { };
    let text = array_span(d@text);
    if (size > len(text) || after > len(text)) {
        return Option<EditError>::Some(EditError::NoMemory);
    } else { };
    let tail = kept - at;
    copy_elements(subspan(text, at + len(piece), tail), subspan(text, at + removed, tail));
    copy_elements(subspan(text, at, len(piece)+usize(1)), piece);
    store(d@size, after);
    Option<EditError>::None
}

fn save_history(d: ref<write,Document>, at: usize, removed: usize, added: usize) -> Option<EditError> {
    let size = read(d@size);
    if (at > size || removed > size - at) {
        return Option<EditError>::Some(EditError::BadRange(at));
    } else { };
    let edits = array_span(d@edits);
    let count = read(d@edit_count);
    let saved = array_span(d@saved);
    let used = read(d@saved_size);
    let text = array_span(d@text);
    if (count >= len(edits) || used > len(saved)) {
        return Option<EditError>::Some(EditError::HistoryFull);
    } else { };
    if (removed > len(saved) - used || size > len(text)) {
        return Option<EditError>::Some(EditError::HistoryFull);
    } else { };
    copy_elements(subspan(saved, used, removed), subspan(text, at, removed));
    store(element(edits, count), Edit { at: at, added: added, removed: removed, saved: used });
    store(d@edit_count, count + usize(1));
    store(d@saved_size, used + removed);
    Option<EditError>::None
}

fn drop_last_edit(d: ref<write,Document>) -> Option<Edit> {
    let edits = array_span(d@edits);
    let count = read(d@edit_count);
    if (count == usize(0) || count > len(edits)) {
        return Option<Edit>::None;
    } else { };
    let edit = read(element(edits, count - usize(1)));
    store(d@edit_count, count - usize(1));
    store(d@saved_size, edit@saved);
    Option<Edit>::Some(edit)
}

fn change(d: ref<write,Document>, at: usize, removed: usize, piece: span<read,u8>) -> Option<EditError> {
    match save_history(d, at, removed, len(piece)) {
        Some(e) => { return Option<EditError>::Some(e); },
        None => { unit },
    };
    match splice(d, at, removed, piece) {
        Some(e) => {
            drop_last_edit(d);
            return Option<EditError>::Some(e);
        },
        None => { unit },
    };
    index_lines(d)
}

fn insert(d: ref<write,Document>, at: usize, piece: span<read,u8>) -> Option<EditError> {
    change(d, at, usize(0), piece)
}

fn delete(d: ref<write,Document>, at: usize, count: usize) -> Option<EditError> {
    let empty = Array<u8,0>{};
    loan_read(empty) { |r| change(d, at, count, array_span(r)) }
}

fn undo(d: ref<write,Document>) -> Option<EditError> {
    let edit = match drop_last_edit(d) {
        None => { return Option<EditError>::Some(EditError::NothingToUndo); },
        Some(e) => { e },
    };
    let saved = array_span(d@saved);
    if (edit@saved > len(saved) || edit@removed > len(saved) - edit@saved) {
        return Option<EditError>::Some(EditError::NothingToUndo);
    } else { };
    match splice_saved(d, edit@at, edit@added, edit@saved, edit@removed) {
        Some(e) => { Option<EditError>::Some(e) },
        None => { index_lines(d) },
    }
}

fn count_lines(text: span<read,u8>) -> usize {
    loop (i = usize(0), lines = usize(1)) {
        if (i < len(text)) {
            if (read(element(text, i)) == u8(10)) {
                continue(i + usize(1), lines + usize(1));
            } else {
                continue(i + usize(1), lines);
            }
        } else {
            break lines;
        }
    }
}

fn fill_lines(lines: span<write,usize>, text: span<read,u8>) -> usize {
    if (len(lines) == usize(0)) {
        return usize(0);
    } else { };
    store(element(lines, usize(0)), usize(0));
    loop (i = usize(0), count = usize(1)) {
        if (i < len(text) && count < len(lines)) {
            if (read(element(text, i)) == u8(10)) {
                store(element(lines, count), i + usize(1));
                continue(i + usize(1), count + usize(1));
            } else {
                continue(i + usize(1), count);
            }
        } else {
            break count;
        }
    }
}

fn index_lines(d: ref<write,Document>) -> Option<EditError> {
    let text = array_span(d@text);
    let size = read(d@size);
    if (size > len(text)) {
        return Option<EditError>::Some(EditError::BadRange(size));
    } else { };
    let body = subspan(text, usize(0), size);
    let need = count_lines(body);
    if (need > len(array_span(d@lines))) {
        if (need > usize(100000000)) {
            return Option<EditError>::Some(EditError::NoMemory);
        } else { };
        match try_heap_array<usize>(need * usize(2)) {
            None => { return Option<EditError>::Some(EditError::NoMemory); },
            Some(bigger) => { release_heap(replace(d@lines, bigger)) },
        };
    } else { };
    store(d@line_count, fill_lines(array_span(d@lines), body));
    Option<EditError>::None
}

fn line_range(d: ref<read,Document>, number: usize) -> Option<Range> {
    let lines = array_span(d@lines);
    let count = read(d@line_count);
    let size = read(d@size);
    if (number >= count || number >= len(lines)) {
        return Option<Range>::None;
    } else { };
    let start = read(element(lines, number));
    let next = number + usize(1);
    let end = if (next < count && next < len(lines)) {
        let after = read(element(lines, next));
        if (after > usize(0)) { after - usize(1) } else { usize(0) }
    } else {
        size
    };
    if (start <= end) { Option<Range>::Some(Range { start: start, size: end - start }) } else { Option<Range>::None }
}

fn equal_at(text: span<read,u8>, at: usize, word: span<read,u8>) -> bool {
    if (at > len(text) || len(word) > len(text) - at) {
        return false;
    } else { };
    loop (i = usize(0)) {
        if (i < len(word)) {
            if (read(element(text, at + i)) == read(element(word, i))) { continue(i + usize(1)); } else { break false; }
        } else {
            break true;
        }
    }
}

fn find(d: ref<read,Document>, word: span<read,u8>, from: usize) -> Option<usize> {
    let all = array_span(d@text);
    let size = read(d@size);
    if (size > len(all)) {
        return Option<usize>::None;
    } else { };
    let text = subspan(all, usize(0), size);
    loop (i = from) {
        if (i < len(text)) {
            if (equal_at(text, i, word)) { break Option<usize>::Some(i); } else { continue(i + usize(1)); }
        } else {
            break Option<usize>::None;
        }
    }
}

fn replace_first(d: ref<write,Document>, word: span<read,u8>, piece: span<read,u8>, from: usize) -> Option<usize> {
    let at = match find(d, word, from) {
        None => { return Option<usize>::None; },
        Some(i) => { i },
    };
    match change(d, at, len(word), piece) {
        Some(e) => { Option<usize>::None },
        None => {
            if (at <= usize(100000000) && len(piece) <= usize(100000000)) {
                Option<usize>::Some(at + len(piece))
            } else {
                Option<usize>::None
            }
        },
    }
}

fn replace_every(d: ref<write,Document>, word: span<read,u8>, piece: span<read,u8>) -> u32 {
    if (len(word) == usize(0)) {
        return u32(0);
    } else { };
    loop (from = usize(0), done = u32(0)) {
        match replace_first(d, word, piece, from) {
            None => { break done; },
            Some(next) => {
                if (done < u32(1000000)) { continue(next, done + u32(1)); } else { break done; }
            },
        }
    }
}

fn line_number_of(d: ref<read,Document>, at: usize) -> usize {
    let lines = array_span(d@lines);
    let count = read(d@line_count);
    if (count > len(lines)) {
        return usize(0);
    } else { };
    loop (lo = usize(0), hi = count) {
        if (lo < hi) {
            let mid = lo + { hi - lo } / usize(2);
            if (read(element(lines, mid)) <= at) { continue(mid + usize(1), hi); } else { continue(lo, mid); }
        } else {
            break lo;
        }
    }
}

fn line_is(d: ref<read,Document>, number: usize, want: span<read,u8>) -> bool {
    match line_range(d, number) {
        None => { false },
        Some(range) => { range@size == len(want) && equal_at(array_span(d@text), range@start, want) },
    }
}

fn worked(result: Option<EditError>) -> bool {
    match result {
        None => { true },
        Some(e) => { false },
    }
}

fn error_place(result: Option<EditError>) -> usize {
    match result {
        None => { usize(0) },
        Some(e) => {
            match e {
                BadRange(at) => { at },
                NoMemory => { usize(1) },
                HistoryFull => { usize(2) },
                NothingToUndo => { usize(3) },
            }
        },
    }
}

fn main() -> unit {
    let first = Array<u8,27>{u8(111), u8(110), u8(101), u8(32), u8(102), u8(105), u8(115), u8(104), u8(10), u8(116), u8(119), u8(111), u8(32), u8(102), u8(105), u8(115), u8(104), u8(10), u8(114), u8(101), u8(100), u8(32), u8(102), u8(105), u8(115), u8(104), u8(10)};
    let blue = Array<u8,9>{u8(98), u8(108), u8(117), u8(101), u8(32), u8(102), u8(105), u8(115), u8(104)};
    let fish = Array<u8,4>{u8(102), u8(105), u8(115), u8(104)};
    let bird = Array<u8,7>{u8(115), u8(112), u8(97), u8(114), u8(114), u8(111), u8(119)};
    let two_bird = Array<u8,11>{u8(116), u8(119), u8(111), u8(32), u8(115), u8(112), u8(97), u8(114), u8(114), u8(111), u8(119)};
    let two_fish = Array<u8,8>{u8(116), u8(119), u8(111), u8(32), u8(102), u8(105), u8(115), u8(104)};
    let title = Array<u8,8>{u8(65), u8(110), u8(105), u8(109), u8(97), u8(108), u8(115), u8(10)};
    match open_document(usize(8), usize(64)) {
        None => { unit },
        Some(d) => {
            let a = loan_write(d) { |w| loan_read(first) { |r| worked(insert(w, usize(0), array_span(r))) } };
            let b = loan_write(d) { |w| loan_read(blue) { |r| worked(insert(w, usize(27), array_span(r))) } };
            let line_total = loan_read(d) { |r| read(r@line_count) };
            let fourth = loan_read(d) { |r| loan_read(blue) { |s| line_is(r, usize(3), array_span(s)) } };
            let changed = loan_write(d) { |w|
                loan_read(fish) { |f| loan_read(bird) { |s| replace_every(w, array_span(f), array_span(s)) } }
            };
            let bird_line = loan_read(d) { |r| loan_read(two_bird) { |s| line_is(r, usize(1), array_span(s)) } };
            let long_size = loan_read(d) { |r| read(r@size) };
            let c = loan_write(d) { |w| worked(undo(w)) && worked(undo(w)) && worked(undo(w)) && worked(undo(w)) };
            let fish_line = loan_read(d) { |r| loan_read(two_fish) { |s| line_is(r, usize(1), array_span(s)) } };
            let short_size = loan_read(d) { |r| read(r@size) };
            let e = loan_write(d) { |w| loan_read(title) { |r| worked(insert(w, usize(0), array_span(r))) } };
            let f = loan_write(d) { |w| worked(delete(w, usize(8), usize(9))) };
            let moved_line = loan_read(d) { |r| loan_read(two_fish) { |s| line_is(r, usize(1), array_span(s)) } };
            let found = loan_read(d) { |r|
                loan_read(blue) { |s|
                    match find(r, array_span(s), usize(0)) {
                        None => { usize(999) },
                        Some(at) => { line_number_of(r, at) },
                    }
                }
            };
            let refused = loan_write(d) { |w| error_place(delete(w, usize(30), usize(50))) };
            let final_size = loan_read(d) { |r| read(r@size) };
            close_document(d);
            assert(a);
            assert(b);
            assert(line_total == usize(4));
            assert(fourth);
            assert(changed == u32(4));
            assert(bird_line);
            assert(long_size == usize(48));
            assert(c);
            assert(fish_line);
            assert(short_size == usize(36));
            assert(e);
            assert(f);
            assert(moved_line);
            assert(found == usize(4));
            assert(refused == usize(30));
            assert(final_size == usize(35));
        },
    }
}
