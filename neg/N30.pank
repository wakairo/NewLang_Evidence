struct Booking { id: u32, room: u32, start: u32, end: u32 }
struct Book { entries: HeapArray<Booking>, used: usize, next_id: u32 }
struct Gap { start: u32, size: u32 }

sum Request { Accepted(u32), Clash(u32), BadTime, BadRoom, NoSpace, }

fn day_start() -> u32 { u32(480) }
fn day_end() -> u32 { u32(1200) }
fn room_count() -> u32 { u32(3) }

fn overlaps(a: Booking, b: Booking) -> bool {
    a@room == b@room && a@start < b@end && b@start < a@end
}

fn comes_before(a: Booking, b: Booking) -> bool {
    if (a@room == b@room) { a@start < b@start } else { a@room < b@room }
}

fn find_clash(entries: span<read,Booking>, wanted: Booking) -> Option<u32> {
    loop (i = usize(0)) {
        if (i < len(entries)) {
            let b = read(element(entries, i));
            if (overlaps(b, wanted)) {
                break Option<u32>::Some(b@id);
            } else { continue(i + usize(1)); }
        } else { break Option<u32>::None; }
    }
}

fn is_time_valid(start: u32, end: u32) -> bool {
    day_start() <= start && start < end && end <= day_end()
}

fn grow(book: ref<write,Book>) -> bool {
    let size = len(array_span(book@entries));
    if (size > usize(10000)) {
        return false;
    } else { };
    match try_heap_array<Booking>(size + usize(4)) {
        None => { false },
        Some(bigger) => {
            let copied = loan_write(bigger) { |w|
                let to = array_span(w);
                let from = array_span(book@entries);
                if (len(from) <= len(to)) {
                    copy_elements(subspan(to, usize(0), len(from)), from);
                    true
                } else { false }
            };
            if (copied) {
                release_heap(replace(book@entries, bigger));
                true
            } else {
                release_heap(bigger);
                false
            }
        },
    }
}

fn append(book: ref<write,Book>, booking: Booking) -> bool {
    let used = read(book@used);
    let has_room = used < len(array_span(book@entries)) || grow(book);
    if (has_room) {
        let entries = array_span(book@entries);
        if (used < len(entries)) {
            store(element(entries, used), booking);
            store(book@used, used + usize(1));
            true
        } else { false }
    } else { false }
}

fn clash_in(book: ref<read,Book>, wanted: Booking) -> Option<u32> {
    let entries = array_span(book@entries);
    let used = read(book@used);
    if (used <= len(entries)) {
        find_clash(subspan(entries, usize(0), used), wanted)
    } else { Option<u32>::None }
}

fn reserve(book: ref<write,Book>, room: u32, start: u32, end: u32) -> Request {
    if (room >= room_count()) {
        return Request::BadRoom;
    } else { };
    if (!is_time_valid(start, end)) {
        return Request::BadTime;
    } else { };
    let id = read(book@next_id);
    let wanted = Booking { id: id, room: room, start: start, end: end };
    match clash_in(book, wanted) {
        Some(other) => { Request::Clash(other) },
        None => {
            if (id < u32(4294967295) && append(book, wanted)) {
                store(book@next_id, id + u32(1));
                Request::Accepted(id)
            } else { Request::NoSpace }
        },
    }
}

fn find_booking(entries: span<read,Booking>, id: u32) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(entries)) {
            let b = read(element(entries, i));
            if (b@id == id) { break Option<usize>::Some(i); } else { continue(i + usize(1)); }
        } else { break Option<usize>::None; }
    }
}

fn cancel(book: ref<write,Book>, id: u32) -> bool {
    let entries = array_span(book@entries);
    let used = read(book@used);
    if (used == usize(0) || used > len(entries)) {
        return false;
    } else { };
    match find_booking(subspan(entries, usize(0), used), id) {
        None => { false },
        Some(at) => {
            let last = used - usize(1);
            assert(at <= last);
            let moved = read(element(entries, last));
            store(element(entries, at), moved);
            store(book@used, last);
            true
        },
    }
}

fn merge(left: span<read,Booking>, right: span<read,Booking>, out: span<write,Booking>) -> unit {
    loop (l = usize(0), r = usize(0)) {
        assert(l <= len(left) && r <= len(right));
        let more_left = l < len(left);
        let more_right = r < len(right);
        if (!more_left && !more_right) {
            break unit;
        } else {
            let take_left = if (more_left && more_right) {
                !comes_before(read(element(right, r)), read(element(left, l)))
            } else { more_left };
            if (l <= len(out) && r < len(out) - l) {
                let place = element(out, l + r);
                if (take_left) {
                    store(place, read(element(left, l)));
                    continue(l + usize(1), r);
                } else {
                    store(place, read(element(right, r)));
                    continue(l, r + usize(1));
                }
            } else { break unit; }
        }
    }
}

fn merge_sort(items: span<write,Booking>, scratch: span<write,Booking>) -> unit {
    if (len(items) < usize(2) || len(scratch) != len(items)) {
        unit
    } else {
        let half = len(items) / usize(2);
        let rest = len(items) - half;
        merge_sort(subspan(items, usize(0), half), subspan(scratch, usize(0), half));
        merge_sort(subspan(items, half, rest), subspan(scratch, half, rest));
        merge(subspan(items, usize(0), half), subspan(items, half, rest), scratch);
        copy_elements(items, scratch)
    }
}

fn sort_book(book: ref<write,Book>) -> bool {
    let used = read(book@used);
    let entries = array_span(book@entries);
    if (used > len(entries)) {
        return false;
    } else { };
    match try_heap_array<Booking>(used) {
        None => { false },
        Some(scratch) => {
            loan_write(scratch) { |w| merge_sort(subspan(entries, usize(0), used), array_span(w)) };
            true
        },
    }
}

fn minutes_used(book: ref<read,Book>, room: u32) -> u32 {
    let entries = array_span(book@entries);
    let used = read(book@used);
    loop (i = usize(0), minutes = u32(0)) {
        if (i < used && i < len(entries)) {
            let b = read(element(entries, i));
            if (b@room == room && b@start < b@end) {
                let size = b@end - b@start;
                if (minutes <= u32(4294967295) - size) {
                    continue(i + usize(1), minutes + size);
                } else { break minutes; }
            } else { continue(i + usize(1), minutes); }
        } else { break minutes; }
    }
}

fn first_gap(book: ref<read,Book>, room: u32, wanted: u32) -> Option<Gap> {
    let entries = array_span(book@entries);
    let used = read(book@used);
    loop (i = usize(0), free_from = day_start()) {
        if (i < used && i < len(entries)) {
            let b = read(element(entries, i));
            if (b@room != room) {
                continue(i + usize(1), free_from);
            } else {
                if (free_from < b@start && b@start - free_from >= wanted) {
                    break Option<Gap>::Some(Gap { start: free_from, size: b@start - free_from });
                } else { continue(i + usize(1), b@end); }
            }
        } else {
            let end = day_end();
            if (free_from < end && end - free_from >= wanted) {
                break Option<Gap>::Some(Gap { start: free_from, size: end - free_from });
            } else { break Option<Gap>::None; }
        }
    }
}

fn request_code(r: Request) -> u32 {
    match r {
        Accepted(id) => { id },
        Clash(other) => { if (other < u32(1000)) { u32(1000) + other } else { u32(1999) } },
        BadTime => { u32(2001) },
        BadRoom => { u32(2002) },
        NoSpace => { u32(2003) },
    }
}

fn gap_code(g: Option<Gap>) -> u32 {
    match g {
        None => { u32(0) },
        Some(found) => {
            if (found@start <= u32(1440) && found@size <= u32(1440)) {
                found@start * u32(10000) + found@size
            } else { u32(1) }
        },
    }
}

fn room_of(book: ref<read,Book>, at: usize) -> u32 {
    let entries = array_span(book@entries);
    if (at < len(entries)) {
        let b = read(element(entries, at));
        b@room
    } else { u32(99) }
}

fn start_of(book: ref<read,Book>, at: usize) -> u32 {
    let entries = array_span(book@entries);
    if (at < len(entries)) {
        let b = read(element(entries, at));
        b@start
    } else { u32(0) }
}

fn fill_book(book: ref<write,Book>) -> unit {
    let a = request_code(reserve(book, u32(1), u32(600), u32(660)));
    let b = request_code(reserve(book, u32(0), u32(480), u32(540)));
    let c = request_code(reserve(book, u32(1), u32(630), u32(700)));
    assert(a == u32(1) && b == u32(2) && c == u32(1001));
    let d = request_code(reserve(book, u32(1), u32(660), u32(720)));
    let e = request_code(reserve(book, u32(2), u32(900), u32(900)));
    let f = request_code(reserve(book, u32(3), u32(900), u32(960)));
    assert(d == u32(3) && e == u32(2001) && f == u32(2002));
    let g = request_code(reserve(book, u32(0), u32(1000), u32(1200)));
    let h = request_code(reserve(book, u32(1), u32(480), u32(510)));
    let i = request_code(reserve(book, u32(2), u32(700), u32(1201)));
    assert(g == u32(4) && h == u32(5) && i == u32(2001));
    let j = request_code(reserve(book, u32(0), u32(540), u32(570)));
    assert(j == u32(6))
}

fn check_book(book: ref<write,Book>) -> unit {
    fill_book(book);
    let sorted = sort_book(book);
    assert(sorted);
    let r0 = room_of(book, usize(0));
    let r2 = room_of(book, usize(2));
    let r3 = room_of(book, usize(3));
    let r5 = room_of(book, usize(5));
    assert(r0 == u32(0) && r2 == u32(0) && r3 == u32(1) && r5 == u32(1));
    let s1 = start_of(book, usize(1));
    let s3 = start_of(book, usize(3));
    let s4 = start_of(book, usize(4));
    assert(s1 == u32(540) && s3 == u32(480) && s4 == u32(600));
    let room0 = minutes_used(book, u32(0));
    let room1 = minutes_used(book, u32(1));
    let room2 = minutes_used(book, u32(2));
    assert(room0 == u32(290) && room1 == u32(150) && room2 == u32(0));
    let short_gap = gap_code(first_gap(book, u32(1), u32(60)));
    let long_gap = gap_code(first_gap(book, u32(1), u32(120)));
    let no_gap = gap_code(first_gap(book, u32(0), u32(500)));
    assert(short_gap == u32(5100090) && long_gap == u32(7200480) && no_gap == u32(0));
    let cancelled = cancel(book, u32(1));
    let twice = cancel(book, u32(1));
    assert(cancelled && !twice);
    let again = request_code(reserve(book, u32(1), u32(600), u32(660)));
    assert(again == u32(7));
    let after = minutes_used(book, u32(1));
    assert(after == u32(150));
}

fn main() -> unit {
    match try_heap_array<Booking>(usize(4)) {
        None => { assert(false) },
        Some(entries) => {
            let book = Book { entries: entries, used: usize(0), next_id: u32(1) };
            loan_write(book) { |w| check_book(w) };
            let Book { entries: last_entries, used, next_id } = book;
            release_heap(last_entries);
            assert(used == usize(6) && next_id == u32(8))
        },
    }
}
