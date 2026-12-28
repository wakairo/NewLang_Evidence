struct Archive { bytes: HeapArray<u8>, used: usize, files: usize, room: usize }
struct Entry { start: usize, packed: usize, size: usize, check: u32, squeezed: bool }
struct Stored { squeezed: bool, size: usize }

sum ArchiveError { BadMagic, BadCount(usize), BadBounds(usize), BadCheck(usize), BadPacking(usize), NotFound, NoRoom, NoMemory, }

fn put_u32(out: span<write,u8>, at: usize, value: u32) -> bool {
    if (at > len(out) || len(out) - at < usize(4)) { return false; } else { };
    let field = subspan(out, at, usize(4));
    store(element(field, usize(0)), u8(value % u32(256)));
    store(element(field, usize(1)), u8(value / u32(256) % u32(256)));
    store(element(field, usize(2)), u8(value / u32(65536) % u32(256)));
    store(element(field, usize(3)), u8(value / u32(16777216)));
    true
}

fn get_u32(from: span<read,u8>, at: usize) -> u32 {
    if (at > len(from) || len(from) - at < usize(4)) { return u32(0); } else { };
    let field = subspan(from, at, usize(4));
    let a = u32(read(element(field, usize(0))));
    let b = u32(read(element(field, usize(1))));
    let c = u32(read(element(field, usize(2))));
    let d = u32(read(element(field, usize(3))));
    a + b * u32(256) + c * u32(65536) + d * u32(16777216)
}

fn checksum(bytes: span<read,u8>) -> u32 {
    loop (i = usize(0), a = u32(1), b = u32(0)) {
        if (i < len(bytes)) {
            let next = { a + u32(read(element(bytes, i))) } % u32(65521);
            continue(i + usize(1), next, { b + next } % u32(65521));
        } else {
            assert(a < u32(65521) && b < u32(65521));
            break b * u32(65536) + a;
        }
    }
}

fn run_length(bytes: span<read,u8>, start: usize) -> usize {
    if (start >= len(bytes)) { return usize(0); } else { };
    let left = len(bytes) - start;
    let first = read(element(bytes, start));
    loop (count = usize(1)) {
        if (count < left && count < usize(255)) {
            if (read(element(bytes, start + count)) == first) { continue(count + usize(1)); } else { break count; }
        } else { break count; }
    }
}

fn squeeze(from: span<read,u8>, to: span<write,u8>) -> Option<usize> {
    loop (i = usize(0), out = usize(0)) {
        if (i < len(from)) {
            let count = run_length(from, i);
            assert(count >= usize(1) && count <= usize(255) && count <= len(from) - i);
            if (out > len(to) || len(to) - out < usize(2)) { break Option<usize>::None; } else { };
            store(element(to, out), u8(count));
            store(element(to, out + usize(1)), read(element(from, i)));
            continue(i + count, out + usize(2));
        } else { break Option<usize>::Some(out); }
    }
}

fn fill(to: span<write,u8>, value: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(to)) { store(element(to, i), value); continue(i + usize(1)); } else { break unit; }
    }
}

fn expand(from: span<read,u8>, to: span<write,u8>) -> bool {
    loop (i = usize(0), out = usize(0)) {
        if (i < len(from) && len(from) - i >= usize(2)) {
            let count = usize(read(element(from, i)));
            if (out > len(to) || count > len(to) - out) { break false; } else { };
            fill(subspan(to, out, count), read(element(from, i + usize(1))));
            continue(i + usize(2), out + count);
        } else { break i == len(from) && out == len(to); }
    }
}

fn new_archive(files: usize, room: usize) -> Option<Archive> {
    if (files > usize(1000) || room > usize(1000000)) { return Option<Archive>::None; } else { };
    let start = files * usize(28) + usize(8);
    match try_heap_array<u8>(start + room) {
        None => { Option<Archive>::None },
        Some(bytes) => {
            loan_write(bytes) { |w|
                let all = array_span(w);
                let magic_ok = put_u32(all, usize(0), u32(827018576));
                let count_ok = put_u32(all, usize(4), u32(0));
            };
            Option<Archive>::Some(Archive { bytes: bytes, used: start, files: usize(0), room: files })
        },
    }
}

fn end_archive(a: Archive) -> unit {
    let Archive { bytes, used, files, room } = a;
    release_heap(bytes)
}

fn entry_place(index: usize) -> usize {
    if (index < usize(100000)) { index * usize(28) + usize(8) } else { usize(4000000) }
}

fn write_entry(all: span<write,u8>, index: usize, name: span<read,u8>, entry: Entry) -> bool {
    let at = entry_place(index);
    if (at > len(all) || len(all) - at < usize(28) || len(name) > usize(12)) { return false; } else { };
    if (entry@start > usize(4000000000) || entry@packed > usize(4000000000) || entry@size > usize(2000000000)) {
        return false;
    } else { };
    let record = subspan(all, at, usize(28));
    fill(subspan(record, usize(0), usize(12)), u8(0));
    copy_elements(subspan(record, usize(0), len(name)), name);
    let flag = if (entry@squeezed) { u32(2147483648) } else { u32(0) };
    put_u32(record, usize(12), u32(entry@start))
        && put_u32(record, usize(16), u32(entry@packed))
        && put_u32(record, usize(20), u32(entry@size) + flag)
        && put_u32(record, usize(24), entry@check)
}

fn read_entry(all: span<read,u8>, index: usize) -> Option<Entry> {
    let at = entry_place(index);
    if (at > len(all) || len(all) - at < usize(28)) { return Option<Entry>::None; } else { };
    let record = subspan(all, at, usize(28));
    let size = get_u32(record, usize(20));
    let squeezed = size >= u32(2147483648);
    Option<Entry>::Some(Entry {
        start: usize(get_u32(record, usize(12))),
        packed: usize(get_u32(record, usize(16))),
        size: usize(size % u32(2147483648)),
        check: get_u32(record, usize(24)),
        squeezed: squeezed
    })
}

fn store_body(room: span<write,u8>, body: span<read,u8>) -> Option<Stored> {
    match squeeze(body, room) {
        Some(packed) => {
            if (packed < len(body)) { return Option<Stored>::Some(Stored { squeezed: true, size: packed }); } else { };
        },
        None => { },
    };
    if (len(body) <= len(room)) {
        copy_elements(subspan(room, usize(0), len(body)), body);
        Option<Stored>::Some(Stored { squeezed: false, size: len(body) })
    } else { Option<Stored>::None }
}

fn add_file(a: ref<write,Archive>, name: span<read,u8>, body: span<read,u8>) -> Result<usize,ArchiveError> {
    let index = read(a@files);
    let used = read(a@used);
    let all = array_span(a@bytes);
    if (index >= read(a@room) || used > len(all)) { return Result<usize,ArchiveError>::Err(ArchiveError::NoRoom); } else { };
    let stored = match store_body(subspan(all, used, len(all) - used), body) {
        None => { return Result<usize,ArchiveError>::Err(ArchiveError::NoRoom); },
        Some(b) => { b },
    };
    let entry = Entry {
        start: used,
        packed: stored@size,
        size: len(body),
        check: checksum(body),
        squeezed: stored@squeezed
    };
    if (!write_entry(all, index, name, entry)) { return Result<usize,ArchiveError>::Err(ArchiveError::NoRoom); } else { };
    let packed = stored@size;
    assert(packed <= len(all) - used && index < usize(1000));
    store(a@used, used + packed);
    store(a@files, index + usize(1));
    let counted = put_u32(all, usize(4), u32(index + usize(1)));
    Result<usize,ArchiveError>::Ok(packed)
}

fn name_matches(record: span<read,u8>, name: span<read,u8>) -> bool {
    if (len(record) < usize(12) || len(name) > usize(12)) { return false; } else { };
    loop (i = usize(0)) {
        if (i < usize(12)) {
            let want = if (i < len(name)) { read(element(name, i)) } else { u8(0) };
            if (read(element(record, i)) == want) { continue(i + usize(1)); } else { break false; }
        } else { break true; }
    }
}

fn file_count(all: span<read,u8>) -> Result<usize,ArchiveError> {
    if (len(all) < usize(8)) { return Result<usize,ArchiveError>::Err(ArchiveError::BadMagic); } else { };
    if (get_u32(all, usize(0)) != u32(827018576)) { return Result<usize,ArchiveError>::Err(ArchiveError::BadMagic); } else { };
    let count = usize(get_u32(all, usize(4)));
    if (count <= { len(all) - usize(8) } / usize(28)) {
        Result<usize,ArchiveError>::Ok(count)
    } else {
        Result<usize,ArchiveError>::Err(ArchiveError::BadCount(count))
    }
}

fn find_file(all: span<read,u8>, count: usize, name: span<read,u8>) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < count) {
            let at = entry_place(i);
            if (at > len(all) || len(all) - at < usize(28)) { break Option<usize>::None; } else { };
            if (name_matches(subspan(all, at, usize(28)), name)) {
                break Option<usize>::Some(i);
            } else { continue(i + usize(1)); }
        } else { break Option<usize>::None; }
    }
}

fn unpack(all: span<read,u8>, index: usize, entry: Entry, out: span<write,u8>) -> Result<usize,ArchiveError> {
    if (entry@start > len(all) || entry@packed > len(all) - entry@start) {
        return Result<usize,ArchiveError>::Err(ArchiveError::BadBounds(index));
    } else { };
    if (entry@size > len(out)) { return Result<usize,ArchiveError>::Err(ArchiveError::NoRoom); } else { };
    let body = subspan(all, entry@start, entry@packed);
    let target = subspan(out, usize(0), entry@size);
    if (entry@squeezed) {
        if (!expand(body, target)) { return Result<usize,ArchiveError>::Err(ArchiveError::BadPacking(index)); } else { };
    } else {
        if (len(body) != len(target)) { return Result<usize,ArchiveError>::Err(ArchiveError::BadPacking(index)); } else { };
        copy_elements(target, body);
    };
    if (checksum(target) == entry@check) {
        Result<usize,ArchiveError>::Ok(entry@size)
    } else {
        Result<usize,ArchiveError>::Err(ArchiveError::BadCheck(index))
    }
}

fn extract(all: span<read,u8>, name: span<read,u8>, out: span<write,u8>) -> Result<usize,ArchiveError> {
    let count = match file_count(all) {
        Err(e) => { return Result<usize,ArchiveError>::Err(e); },
        Ok(n) => { n },
    };
    match find_file(all, count, name) {
        None => { Result<usize,ArchiveError>::Err(ArchiveError::NotFound) },
        Some(index) => {
            match read_entry(all, index) {
                None => { Result<usize,ArchiveError>::Err(ArchiveError::BadBounds(index)) },
                Some(entry) => { unpack(all, index, entry, out) },
            }
        },
    }
}

fn verify(all: span<read,u8>) -> Result<usize,ArchiveError> {
    let count = match file_count(all) {
        Err(e) => { return Result<usize,ArchiveError>::Err(e); },
        Ok(n) => { n },
    };
    loop (i = usize(0)) {
        if (i < count) {
            match verify_file(all, i) {
                Err(e) => { break Result<usize,ArchiveError>::Err(e); },
                Ok(n) => { continue(i + usize(1)); },
            }
        } else { break Result<usize,ArchiveError>::Ok(count); }
    }
}

fn verify_file(all: span<read,u8>, index: usize) -> Result<usize,ArchiveError> {
    let entry = match read_entry(all, index) {
        None => { return Result<usize,ArchiveError>::Err(ArchiveError::BadBounds(index)); },
        Some(e) => { e },
    };
    match try_heap_array<u8>(entry@size) {
        None => { Result<usize,ArchiveError>::Err(ArchiveError::NoMemory) },
        Some(target) => {
            let result = loan_write(target) { |w| unpack(all, index, entry, array_span(w)) };
            release_heap(target);
            result
        },
    }
}

fn error_code(e: ArchiveError) -> usize {
    match e {
        BadMagic => { usize(10000) },
        BadCount(n) => { usize(20000) },
        BadBounds(i) => { limited(usize(30000), i) },
        BadCheck(i) => { limited(usize(40000), i) },
        BadPacking(i) => { limited(usize(50000), i) },
        NotFound => { usize(60000) },
        NoRoom => { usize(70000) },
        NoMemory => { usize(80000) },
    }
}

fn limited(base: usize, index: usize) -> usize {
    if (base < usize(100000) && index < usize(10000)) { base + index } else { base }
}

fn code_of(r: Result<usize,ArchiveError>) -> usize {
    match r { Ok(n) => { n }, Err(e) => { error_code(e) }, }
}

fn flip(all: span<write,u8>, at: usize) -> unit {
    if (at < len(all)) {
        let place = element(all, at);
        store(place, u8(255) - read(place));
    } else { }
}

fn check_archive(a: ref<read,Archive>) -> usize {
    let all = array_span(a@bytes);
    let used = read(a@used);
    if (used <= len(all)) { code_of(verify(subspan(all, usize(0), used))) } else { usize(90000) }
}

fn extracted_is(a: ref<read,Archive>, name: span<read,u8>, body: span<read,u8>) -> usize {
    let out = Array<u8,32>{
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0),
        u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)
    };
    loan_write(out) { |w|
        let room = array_span(w);
        match extract(array_span(a@bytes), name, room) {
            Err(e) => { error_code(e) },
            Ok(size) => {
                if (size == len(body) && size <= len(room)) {
                    if (checksum(subspan(room, usize(0), size)) == checksum(body)) { size } else { usize(91000) }
                } else { usize(92000) }
            },
        }
    }
}

fn fill_archive(a: ref<write,Archive>) -> unit {
    let readme = Array<u8,10>{u8(114), u8(101), u8(97), u8(100), u8(109), u8(101), u8(46), u8(116), u8(120), u8(116)};
    let readme_body = Array<u8,14>{
        u8(104), u8(101), u8(108), u8(108), u8(111), u8(44), u8(32), u8(97), u8(114), u8(99), u8(104), u8(105), u8(118), u8(101)
    };
    let image = Array<u8,5>{u8(105), u8(109), u8(97), u8(103), u8(101)};
    let image_body = Array<u8,28>{
        u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(35), u8(35), u8(35), u8(35),
        u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46), u8(46)
    };
    let empty = Array<u8,5>{u8(101), u8(109), u8(112), u8(116), u8(121)};
    let nothing = Array<u8,0>{};
    let first = loan_read(readme) { |n| loan_read(readme_body) { |b| code_of(add_file(a, array_span(n), array_span(b))) } };
    let second = loan_read(image) { |n| loan_read(image_body) { |b| code_of(add_file(a, array_span(n), array_span(b))) } };
    let third = loan_read(empty) { |n| loan_read(nothing) { |b| code_of(add_file(a, array_span(n), array_span(b))) } };
    let fourth = loan_read(empty) { |n| loan_read(nothing) { |b| code_of(add_file(a, array_span(n), array_span(b))) } };
    assert(first == usize(14));
    assert(second == usize(6));
    assert(third == usize(0));
    assert(fourth == usize(70000));
    let whole = check_archive(a);
    assert(whole == usize(3));
    let again = loan_read(image) { |n| loan_read(image_body) { |b| extracted_is(a, array_span(n), array_span(b)) } };
    assert(again == usize(28));
    let missing = loan_read(nothing) { |n| extracted_is(a, array_span(n), array_span(n)) };
    assert(missing == usize(60000));
}

fn damage(a: ref<write,Archive>) -> unit {
    let all = array_span(a@bytes);
    flip(all, usize(95));
    let letter = check_archive(a);
    assert(letter == usize(40000));
    flip(all, usize(95));
    flip(all, usize(106));
    let run = check_archive(a);
    assert(run == usize(50001));
    flip(all, usize(106));
    flip(all, usize(23));
    let bounds = check_archive(a);
    assert(bounds == usize(30000));
    flip(all, usize(23));
    flip(all, usize(5));
    let count = check_archive(a);
    assert(count == usize(20000));
    flip(all, usize(5));
    flip(all, usize(0));
    let magic = check_archive(a);
    assert(magic == usize(10000));
    flip(all, usize(0));
    let repaired = check_archive(a);
    assert(repaired == usize(3));
}

fn main() -> unit {
    match new_archive(usize(3), usize(40)) {
        None => { assert(false); },
        Some(a) => {
            loan_write(a) { |w|
                fill_archive(w);
                damage(w);
            };
            assert(a@files == usize(3));
            assert(a@used == usize(112));
            end_archive(a);
        },
    }
}
