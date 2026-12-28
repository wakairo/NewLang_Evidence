struct Entry {
    name_start: usize,
    name_count: usize,
    data_start: usize,
    packed_count: usize,
    plain_count: usize,
    checksum: u32
}

struct Archive {
    names: HeapArray<u8>,
    names_used: usize,
    entries: HeapArray<Entry>,
    entry_count: usize,
    data: HeapArray<u8>,
    data_used: usize
}

struct Match {
    distance: usize,
    count: usize
}

struct Extracted {
    bytes: HeapArray<u8>,
    count: usize
}

sum Damage {
    BadCode,
    BadDistance,
    TooLong,
    WrongLength,
    WrongChecksum,
}

sum Unpacked {
    Whole(Extracted),
    Damaged(Damage),
    NoSuchFile,
    NoMemory,
}

sum Added {
    Stored(usize),
    DuplicateName,
    ArchiveFull,
}

fn shortest_match() -> usize { usize(4) }

fn longest_match() -> usize { usize(127) }

fn longest_literal() -> usize { usize(128) }

fn farthest_match() -> usize { usize(255) }

fn open_archive(name_size: usize, entry_limit: usize, data_size: usize) -> Option<Archive> {
    match try_heap_array<u8>(name_size) {
        None => { Option<Archive>::None },
        Some(names) => {
            match try_heap_array<Entry>(entry_limit) {
                None => {
                    release_heap(names);
                    Option<Archive>::None
                },
                Some(entries) => {
                    match try_heap_array<u8>(data_size) {
                        None => {
                            release_heap(names);
                            release_heap(entries);
                            Option<Archive>::None
                        },
                        Some(data) => {
                            Option<Archive>::Some(Archive {
                                names: names,
                                names_used: usize(0),
                                entries: entries,
                                entry_count: usize(0),
                                data: data,
                                data_used: usize(0)
                            })
                        },
                    }
                },
            }
        },
    }
}

fn close_archive(archive: Archive) -> unit {
    let Archive { names, names_used, entries, entry_count, data, data_used } = archive;
    release_heap(names);
    release_heap(entries);
    release_heap(data)
}

fn checksum_of(bytes: span<read,u8>) -> u32 {
    let base = u32(65521);
    loop (i = usize(0), low = u32(1), high = u32(0)) {
        if (i < len(bytes)) {
            let next_low = {low % base + u32(read(element(bytes, i)))} % base;
            let next_high = {high % base + next_low} % base;
            continue(i + usize(1), next_low, next_high);
        } else {
            return high % base * u32(65536) + low % base;
        }
    }
}

fn same_text(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) {
        return false;
    } else {
    };
    loop (i = usize(0)) {
        if (i < len(a) && i < len(b)) {
            if (read(element(a, i)) == read(element(b, i))) {
                continue(i + usize(1));
            } else {
                return false;
            }
        } else {
            return true;
        }
    }
}

fn match_length(bytes: span<read,u8>, earlier: usize, here: usize) -> usize {
    loop (n = usize(0)) {
        if (n >= longest_match() || earlier >= len(bytes) || here >= len(bytes)) {
            return n;
        } else {
        };
        if (n >= len(bytes) - here || n >= len(bytes) - earlier) {
            return n;
        } else {
        };
        if (read(element(bytes, earlier + n)) == read(element(bytes, here + n))) {
            continue(n + usize(1));
        } else {
            return n;
        }
    }
}

fn best_match(bytes: span<read,u8>, here: usize) -> Match {
    let farthest = if (here < farthest_match()) { here } else { farthest_match() };
    let none = Match { distance: usize(0), count: usize(0) };
    loop (distance = usize(1), best = none) {
        if (distance <= farthest && distance <= here) {
            let count = match_length(bytes, here - distance, here);
            if (count > best@count) {
                continue(distance + usize(1), Match { distance: distance, count: count });
            } else {
                continue(distance + usize(1), best);
            }
        } else {
            return best;
        }
    }
}

fn put_literals(out: span<write,u8>, at: usize, bytes: span<read,u8>) -> Option<usize> {
    let count = len(bytes);
    if (count == usize(0)) {
        return Option<usize>::Some(at);
    } else {
    };
    if (count > longest_literal() || at >= len(out)) {
        return Option<usize>::None;
    } else {
    };
    let after = at + usize(1);
    if (count > len(out) - after || count > usize(128)) {
        return Option<usize>::None;
    } else {
    };
    store(element(out, at), u8(count - usize(1)));
    copy_elements(subspan(out, after, count), bytes);
    Option<usize>::Some(after + count)
}

fn put_match(out: span<write,u8>, at: usize, found: Match) -> Option<usize> {
    if (at >= len(out) || found@count > usize(127) || found@distance > usize(255)) {
        return Option<usize>::None;
    } else {
    };
    let second = at + usize(1);
    if (second >= len(out)) {
        return Option<usize>::None;
    } else {
    };
    store(element(out, at), u8(128) + u8(found@count));
    store(element(out, second), u8(found@distance));
    Option<usize>::Some(second + usize(1))
}

fn pack(bytes: span<read,u8>, out: span<write,u8>) -> Option<usize> {
    loop (i = usize(0), literal_start = usize(0), used = usize(0)) {
        if (literal_start > i || i > len(bytes)) {
            return Option<usize>::None;
        } else {
        };
        let waiting = i - literal_start;
        if (i == len(bytes)) {
            return put_literals(out, used, subspan(bytes, literal_start, waiting));
        } else {
        };
        let found = best_match(bytes, i);
        if (found@count >= shortest_match() && found@count <= len(bytes) - i) {
            let after_literals = match put_literals(out, used, subspan(bytes, literal_start, waiting)) {
                None => { return Option<usize>::None; },
                Some(at) => { at },
            };
            match put_match(out, after_literals, found) {
                None => { return Option<usize>::None; },
                Some(at) => { continue(i + found@count, i + found@count, at); },
            }
        } else {
        };
        if (waiting == longest_literal()) {
            match put_literals(out, used, subspan(bytes, literal_start, waiting)) {
                None => { return Option<usize>::None; },
                Some(at) => { continue(i + usize(1), i, at); },
            }
        } else {
            continue(i + usize(1), literal_start, used);
        }
    }
}

fn copy_back(out: span<write,u8>, at: usize, distance: usize, count: usize) -> bool {
    if (distance == usize(0) || distance > at) {
        return false;
    } else {
    };
    loop (n = usize(0)) {
        if (n < count) {
            if (at >= len(out)) {
                return false;
            } else {
            };
            if (n >= len(out) - at) {
                return false;
            } else {
            };
            let to = at + n;
            store(element(out, to), read(element(out, to - distance)));
            continue(n + usize(1));
        } else {
            return true;
        }
    }
}

fn unpack(packed: span<read,u8>, out: span<write,u8>) -> Option<Damage> {
    loop (i = usize(0), made = usize(0)) {
        if (i >= len(packed)) {
            return if (made == len(out)) {
                Option<Damage>::None
            } else {
                Option<Damage>::Some(Damage::WrongLength)
            };
        } else {
        };
        if (made > len(out)) {
            return Option<Damage>::Some(Damage::TooLong);
        } else {
        };
        let code = read(element(packed, i));
        let next = i + usize(1);
        if (code < u8(128)) {
            let count = usize(code) + usize(1);
            if (count > len(packed) - next) {
                return Option<Damage>::Some(Damage::BadCode);
            } else {
            };
            if (count > len(out) - made) {
                return Option<Damage>::Some(Damage::TooLong);
            } else {
            };
            copy_elements(subspan(out, made, count), subspan(packed, next, count));
            continue(next + count, made + count);
        } else {
            if (next >= len(packed)) {
                return Option<Damage>::Some(Damage::BadCode);
            } else {
            };
            let count = usize(code - u8(128));
            let distance = usize(read(element(packed, next)));
            if (count > len(out) - made) {
                return Option<Damage>::Some(Damage::TooLong);
            } else {
            };
            if (copy_back(out, made, distance, count)) {
                continue(next + usize(1), made + count);
            } else {
                return Option<Damage>::Some(Damage::BadDistance);
            }
        }
    }
}

fn find_entry(archive: ref<read,Archive>, name: span<read,u8>) -> Option<Entry> {
    let names = array_span(archive@names);
    let entries = array_span(archive@entries);
    let count = read(archive@entry_count);
    loop (i = usize(0)) {
        if (i < count && i < len(entries)) {
            let entry = read(element(entries, i));
            let start = entry@name_start;
            let size = entry@name_count;
            if (start <= len(names) && size <= len(names) - start) {
                if (same_text(subspan(names, start, size), name)) {
                    return Option<Entry>::Some(entry);
                } else {
                };
            } else {
            };
            continue(i + usize(1));
        } else {
            return Option<Entry>::None;
        }
    }
}

fn add_file(archive: ref<write,Archive>, name: span<read,u8>, bytes: span<read,u8>) -> Added {
    match find_entry(archive, name) {
        Some(_) => { return Added::DuplicateName; },
        None => { unit },
    };
    let names = array_span(archive@names);
    let entries = array_span(archive@entries);
    let data = array_span(archive@data);
    let names_used = read(archive@names_used);
    let entry_count = read(archive@entry_count);
    let data_used = read(archive@data_used);
    if (names_used > len(names) || entry_count >= len(entries) || data_used > len(data)) {
        return Added::ArchiveFull;
    } else {
    };
    if (len(name) > len(names) - names_used) {
        return Added::ArchiveFull;
    } else {
    };
    let room = len(data) - data_used;
    let packed_count = match pack(bytes, subspan(data, data_used, room)) {
        None => { return Added::ArchiveFull; },
        Some(count) => { count },
    };
    if (packed_count > room) {
        return Added::ArchiveFull;
    } else {
    };
    copy_elements(subspan(names, names_used, len(name)), name);
    store(element(entries, entry_count), Entry {
        name_start: names_used,
        name_count: len(name),
        data_start: data_used,
        packed_count: packed_count,
        plain_count: len(bytes),
        checksum: checksum_of(bytes)
    });
    store(archive@names_used, names_used + len(name));
    store(archive@entry_count, entry_count + usize(1));
    store(archive@data_used, data_used + packed_count);
    Added::Stored(packed_count)
}

fn extract(archive: ref<read,Archive>, name: span<read,u8>) -> Unpacked {
    let entry = match find_entry(archive, name) {
        None => { return Unpacked::NoSuchFile; },
        Some(found) => { found },
    };
    let data = array_span(archive@data);
    let start = entry@data_start;
    let count = entry@packed_count;
    if (start > len(data)) {
        return Unpacked::Damaged(Damage::WrongLength);
    } else {
    };
    if (count > len(data) - start) {
        return Unpacked::Damaged(Damage::WrongLength);
    } else {
    };
    match try_heap_array<u8>(entry@plain_count) {
        None => { Unpacked::NoMemory },
        Some(bytes) => {
            let damage = loan_write(bytes) { |w| unpack(subspan(data, start, count), array_span(w)) };
            match damage {
                Some(kind) => {
                    release_heap(bytes);
                    return Unpacked::Damaged(kind);
                },
                None => { unit },
            };
            let checksum = loan_read(bytes) { |r| checksum_of(array_span(r)) };
            if (checksum == entry@checksum) {
                Unpacked::Whole(Extracted { bytes: bytes, count: entry@plain_count })
            } else {
                release_heap(bytes);
                Unpacked::Damaged(Damage::WrongChecksum)
            }
        },
    }
}

fn damage_code(damage: Damage) -> u8 {
    match damage {
        BadCode => { u8(1) },
        BadDistance => { u8(2) },
        TooLong => { u8(3) },
        WrongLength => { u8(4) },
        WrongChecksum => { u8(5) },
    }
}

fn result_code(result: Unpacked, wanted: span<read,u8>) -> u8 {
    match result {
        Whole(file) => {
            let Extracted { bytes, count } = file;
            let same = loan_read(bytes) { |r| same_text(array_span(r), wanted) };
            release_heap(bytes);
            if (same && count == len(wanted)) { u8(0) } else { u8(20) }
        },
        Damaged(damage) => { damage_code(damage) },
        NoSuchFile => { u8(10) },
        NoMemory => { u8(11) },
    }
}

fn packed_size(result: Added) -> usize {
    match result {
        Stored(count) => { count },
        DuplicateName => { usize(9001) },
        ArchiveFull => { usize(9002) },
    }
}

fn name_song() -> Array<u8,8> {
    Array<u8,8>{
        u8(115), u8(111), u8(110), u8(103), u8(46), u8(116), u8(120), u8(116)
    }
}
fn name_plain() -> Array<u8,9> {
    Array<u8,9>{
        u8(112), u8(108), u8(97), u8(105), u8(110), u8(46), u8(116), u8(120), u8(116)
    }
}
fn name_runs() -> Array<u8,8> {
    Array<u8,8>{
        u8(114), u8(117), u8(110), u8(115), u8(46), u8(98), u8(105), u8(110)
    }
}
fn name_other() -> Array<u8,5> {
    Array<u8,5>{
        u8(111), u8(116), u8(104), u8(101), u8(114)
    }
}
fn song_text() -> Array<u8,68> {
    Array<u8,68>{
        u8(114), u8(111), u8(119), u8(32), u8(114), u8(111), u8(119), u8(32), u8(114), u8(111), u8(119), u8(32),
        u8(121), u8(111), u8(117), u8(114), u8(32), u8(98), u8(111), u8(97), u8(116), u8(44), u8(32), u8(114),
        u8(111), u8(119), u8(32), u8(114), u8(111), u8(119), u8(32), u8(114), u8(111), u8(119), u8(32), u8(121),
        u8(111), u8(117), u8(114), u8(32), u8(98), u8(111), u8(97), u8(116), u8(44), u8(32), u8(103), u8(101),
        u8(110), u8(116), u8(108), u8(121), u8(32), u8(100), u8(111), u8(119), u8(110), u8(32), u8(116), u8(104),
        u8(101), u8(32), u8(115), u8(116), u8(114), u8(101), u8(97), u8(109)
    }
}
fn plain_text() -> Array<u8,7> {
    Array<u8,7>{
        u8(97), u8(98), u8(99), u8(100), u8(101), u8(102), u8(103)
    }
}

fn fill_runs(bytes: span<write,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(bytes)) {
            let value = if (i < usize(200)) { u8(7) } else { u8(i % usize(5)) };
            store(element(bytes, i), value);
            continue(i + usize(1));
        } else {
            break unit;
        }
    }
}

fn overwrite(archive: ref<write,Archive>, at: usize, value: u8) -> unit {
    let data = array_span(archive@data);
    if (at < len(data)) {
        store(element(data, at), value);
    } else {
    };
}

fn check_song(archive: ref<write,Archive>) -> unit {
    let name = name_song();
    let text = song_text();
    let size = loan_read(name) { |n|
        loan_read(text) { |t| packed_size(add_file(archive, array_span(n), array_span(t))) }
    };
    assert(size == usize(45));
    let code = loan_read(name) { |n|
        loan_read(text) { |t| result_code(extract(archive, array_span(n)), array_span(t)) }
    };
    assert(code == u8(0));
    let again = loan_read(name) { |n|
        loan_read(text) { |t| packed_size(add_file(archive, array_span(n), array_span(t))) }
    };
    assert(again == usize(9001));
}

fn check_runs(archive: ref<write,Archive>, bytes: span<read,u8>) -> unit {
    let name = name_runs();
    let size = loan_read(name) { |n| packed_size(add_file(archive, array_span(n), bytes)) };
    assert(size == usize(14));
    let code = loan_read(name) { |n| result_code(extract(archive, array_span(n)), bytes) };
    assert(code == u8(0));
}

fn plain_code(archive: ref<read,Archive>) -> u8 {
    let name = name_plain();
    let text = plain_text();
    loan_read(name) { |n|
        loan_read(text) { |t| result_code(extract(archive, array_span(n)), array_span(t)) }
    }
}

fn check_plain(archive: ref<write,Archive>) -> unit {
    let name = name_plain();
    let text = plain_text();
    let size = loan_read(name) { |n|
        loan_read(text) { |t| packed_size(add_file(archive, array_span(n), array_span(t))) }
    };
    assert(size == usize(8));
    let code = plain_code(archive);
    assert(code == u8(0));
}

fn check_limits(archive: ref<write,Archive>) -> unit {
    let used = read(archive@data_used);
    assert(used == usize(67));
    let name = name_other();
    let text = plain_text();
    let full = loan_read(name) { |n|
        loan_read(text) { |t| packed_size(add_file(archive, array_span(n), array_span(t))) }
    };
    assert(full == usize(9002));
    let missing = loan_read(name) { |n|
        loan_read(text) { |t| result_code(extract(archive, array_span(n)), array_span(t)) }
    };
    assert(missing == u8(10));
}

fn check_damage(archive: ref<write,Archive>) -> unit {
    overwrite(archive, usize(46), u8(122));
    let changed_letter = plain_code(archive);
    assert(changed_letter == u8(5));
    overwrite(archive, usize(45), u8(200));
    let long_match = plain_code(archive);
    assert(long_match == u8(3));
    overwrite(archive, usize(45), u8(129));
    let far_match = plain_code(archive);
    assert(far_match == u8(2));
    overwrite(archive, usize(45), u8(100));
    let long_literal = plain_code(archive);
    assert(long_literal == u8(1));
    overwrite(archive, usize(45), u8(6));
    overwrite(archive, usize(46), u8(97));
    let repaired = plain_code(archive);
    assert(repaired == u8(0));
}

fn check_checksum() -> unit {
    let text = plain_text();
    let checksum = loan_read(text) { |t| checksum_of(array_span(t)) };
    assert(checksum == u32(182125245));
}

fn main() -> unit {
    check_checksum();
    match open_archive(usize(40), usize(4), usize(70)) {
        None => { unit },
        Some(archive) => {
            loan_write(archive) { |w| check_song(w) };
            loan_write(archive) { |w| check_plain(w) };
            match try_heap_array<u8>(usize(300)) {
                None => { unit },
                Some(runs) => {
                    loan_write(runs) { |r| fill_runs(array_span(r)) };
                    loan_write(archive) { |w|
                        loan_read(runs) { |r| check_runs(w, array_span(r)) }
                    };
                    release_heap(runs)
                },
            };
            loan_write(archive) { |w| check_limits(w) };
            loan_write(archive) { |w| check_damage(w) };
            close_archive(archive)
        },
    }
}
