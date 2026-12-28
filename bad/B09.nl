struct Room {
    code: u32,
    capacity: u32,
    first: usize,
    count: usize
}

struct Booking {
    id: u32,
    people: u32,
    start: u32,
    end: u32
}

struct Diary {
    rooms: HeapArray<Room>,
    room_count: usize,
    bookings: HeapArray<Booking>,
    slots_per_room: usize,
    next_id: u32
}

struct Period {
    start: u32,
    end: u32
}

struct Conflict {
    id: u32,
    start: u32,
    end: u32
}

sum BookingResult {
    Booked(u32),
    Overlaps(Conflict),
    BadPeriod,
    UnknownRoom,
    RoomFull,
    TooManyPeople,
}

sum CancelResult {
    Cancelled(Period),
    NotFound,
}

fn open_time() -> u32 { u32(540) }

fn close_time() -> u32 { u32(1080) }

fn open_diary(room_limit: usize, slots_per_room: usize) -> Option<Diary> {
    if (room_limit > usize(1000) || slots_per_room > usize(1000)) {
        return Option<Diary>::None;
    } else {
    };
    match try_heap_array<Room>(room_limit) {
        None => { Option<Diary>::None },
        Some(rooms) => {
            match try_heap_array<Booking>(room_limit * slots_per_room) {
                None => {
                    release_heap(rooms);
                    Option<Diary>::None
                },
                Some(bookings) => {
                    Option<Diary>::Some(Diary {
                        rooms: rooms,
                        room_count: usize(0),
                        bookings: bookings,
                        slots_per_room: slots_per_room,
                        next_id: u32(1)
                    })
                },
            }
        },
    }
}

fn close_diary(diary: Diary) -> unit {
    let Diary { rooms, room_count, bookings, slots_per_room, next_id } = diary;
    release_heap(rooms);
    release_heap(bookings)
}

fn add_room(diary: ref<write,Diary>, code: u32, capacity: u32) -> bool {
    let rooms = array_span(diary@rooms);
    let at = read(diary@room_count);
    let slots = read(diary@slots_per_room);
    if (at >= len(rooms) || at > usize(1000) || slots > usize(1000)) {
        return false;
    } else {
    };
    store(element(rooms, at), Room {
        code: code,
        capacity: capacity,
        first: at * slots,
        count: usize(0)
    });
    store(diary@room_count, at + usize(1));
    true
}

fn find_room(diary: ref<read,Diary>, code: u32) -> Option<usize> {
    let rooms = array_span(diary@rooms);
    let count = read(diary@room_count);
    loop (i = usize(0)) {
        if (i < count && i < len(rooms)) {
            let room = read(element(rooms, i));
            if (room@code == code) {
                return Option<usize>::Some(i);
            } else {
                continue(i + usize(1));
            }
        } else {
            return Option<usize>::None;
        }
    }
}

fn first_not_before(bookings: span<read,Booking>, start: u32) -> usize {
    loop (i = usize(0)) {
        if (i < len(bookings)) {
            let booking = read(element(bookings, i));
            if (booking@start < start) {
                continue(i + usize(1));
            } else {
                return i;
            }
        } else {
            return len(bookings);
        }
    }
}

fn conflict_with(bookings: span<read,Booking>, period: Period) -> Option<Conflict> {
    loop (i = usize(0)) {
        if (i < len(bookings)) {
            let booking = read(element(bookings, i));
            if (booking@start < period@end && period@start < booking@end) {
                return Option<Conflict>::Some(Conflict {
                    id: booking@id,
                    start: booking@start,
                    end: booking@end
                });
            } else {
                continue(i + usize(1));
            }
        } else {
            return Option<Conflict>::None;
        }
    }
}

fn valid_period(period: Period) -> bool {
    period@start < period@end && period@start >= open_time() && period@end <= close_time()
}

fn insert_booking(slots: span<write,Booking>, count: usize, booking: Booking) -> bool {
    if (count >= len(slots)) {
        return false;
    } else {
    };
    let at = first_not_before(subspan(slots, usize(0), count), booking@start);
    if (at > count) {
        return false;
    } else {
    };
    let moved = count - at;
    if (moved > usize(0)) {
        let source = subspan(slots, at, moved);
        let target = subspan(slots, at + usize(1), moved);
        copy_elements(target, source);
    } else {
    };
    store(element(slots, at), booking);
    true
}

fn book(diary: ref<write,Diary>, code: u32, people: u32, start: u32, end: u32) -> BookingResult {
    let period = Period { start: start, end: end };
    if (!valid_period(period)) {
        return BookingResult::BadPeriod;
    } else {
    };
    let at = match find_room(diary, code) {
        None => { return BookingResult::UnknownRoom; },
        Some(found) => { found },
    };
    let rooms = array_span(diary@rooms);
    let all = array_span(diary@bookings);
    let limit = read(diary@slots_per_room);
    if (at >= len(rooms)) {
        return BookingResult::UnknownRoom;
    } else {
    };
    let room = read(element(rooms, at));
    if (people > room@capacity) {
        return BookingResult::TooManyPeople;
    } else {
    };
    let first = room@first;
    let count = room@count;
    if (count >= limit || first > len(all)) {
        return BookingResult::RoomFull;
    } else {
    };
    if (limit > len(all) - first) {
        return BookingResult::RoomFull;
    } else {
    };
    let slots = subspan(all, first, limit);
    match conflict_with(subspan(slots, usize(0), count), period) {
        Some(conflict) => { return BookingResult::Overlaps(conflict); },
        None => { unit },
    };
    let id = read(diary@next_id);
    if (id == u32(4294967295)) {
        return BookingResult::RoomFull;
    } else {
    };
    if (insert_booking(slots, count, Booking { id: id, people: people, start: start, end: end })) {
        let place = element(rooms, at);
        store(place@count, count + usize(1));
        store(diary@next_id, id + u32(1));
        BookingResult::Booked(id)
    } else {
        BookingResult::RoomFull
    }
}

fn room_is_free(diary: ref<read,Diary>, room: Room, period: Period) -> bool {
    let all = array_span(diary@bookings);
    let first = room@first;
    let count = room@count;
    if (count >= read(diary@slots_per_room) || first > len(all)) {
        return false;
    } else {
    };
    if (count > len(all) - first) {
        return false;
    } else {
    };
    match conflict_with(subspan(all, first, count), period) {
        None => { true },
        Some(_) => { false },
    }
}

fn smallest_free_room(diary: ref<read,Diary>, people: u32, period: Period) -> Option<u32> {
    if (!valid_period(period)) {
        return Option<u32>::None;
    } else {
    };
    let rooms = array_span(diary@rooms);
    let count = read(diary@room_count);
    let none = Option<Room>::None;
    let best = loop (i = usize(0), so_far = none) {
        if (i >= count || i >= len(rooms)) {
            break so_far;
        } else {
        };
        let room = read(element(rooms, i));
        let smaller = match so_far {
            None => { true },
            Some(known) => { room@capacity < known@capacity },
        };
        if (smaller && people <= room@capacity && room_is_free(diary, room, period)) {
            continue(i + usize(1), Option<Room>::Some(room));
        } else {
            continue(i + usize(1), so_far);
        }
    };
    match best {
        None => { Option<u32>::None },
        Some(room) => { Option<u32>::Some(room@code) },
    }
}

fn position_of(bookings: span<read,Booking>, id: u32) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(bookings)) {
            let booking = read(element(bookings, i));
            if (booking@id == id) {
                return Option<usize>::Some(i);
            } else {
                continue(i + usize(1));
            }
        } else {
            return Option<usize>::None;
        }
    }
}

fn remove_at(bookings: span<write,Booking>, at: usize) -> bool {
    if (at >= len(bookings)) {
        return false;
    } else {
    };
    let after = len(bookings) - at - usize(1);
    copy_elements(
        subspan(bookings, at, after),
        subspan(bookings, at + usize(1), after)
    );
    true
}

fn cancel(diary: ref<write,Diary>, id: u32) -> CancelResult {
    let rooms = array_span(diary@rooms);
    let all = array_span(diary@bookings);
    let room_count = read(diary@room_count);
    loop (i = usize(0)) {
        if (i < room_count && i < len(rooms)) {
            let place = element(rooms, i);
            let room = read(place);
            let first = room@first;
            let count = room@count;
            if (first > len(all)) {
                return CancelResult::NotFound;
            } else {
            };
            if (count > len(all) - first) {
                return CancelResult::NotFound;
            } else {
            };
            let used = subspan(all, first, count);
            match position_of(used, id) {
                None => { continue(i + usize(1)); },
                Some(at) => {
                    if (at < len(used)) {
                        let booking = read(element(used, at));
                        if (remove_at(used, at)) {
                            store(place@count, count - usize(1));
                            return CancelResult::Cancelled(Period {
                                start: booking@start,
                                end: booking@end
                            });
                        } else {
                            return CancelResult::NotFound;
                        }
                    } else {
                        return CancelResult::NotFound;
                    }
                },
            }
        } else {
            return CancelResult::NotFound;
        }
    }
}

fn gap_from(bookings: span<read,Booking>, earliest: u32, minutes: u32) -> Option<Period> {
    let closing = close_time();
    loop (i = usize(0), free_from = earliest) {
        let free_until = if (i < len(bookings)) {
            let booking = read(element(bookings, i));
            booking@start
        } else {
            closing
        };
        if (free_until >= free_from) {
            if (free_until - free_from >= minutes && free_from <= u32(4294967295) - minutes) {
                return Option<Period>::Some(Period { start: free_from, end: free_from + minutes });
            } else {
            };
        } else {
        };
        if (i < len(bookings)) {
            let booking = read(element(bookings, i));
            let next = if (booking@end > free_from) { booking@end } else { free_from };
            continue(i + usize(1), next);
        } else {
            return Option<Period>::None;
        }
    }
}

fn find_gap(diary: ref<read,Diary>, code: u32, earliest: u32, minutes: u32) -> Option<Period> {
    match find_room(diary, code) {
        None => { Option<Period>::None },
        Some(at) => {
            let rooms = array_span(diary@rooms);
            let all = array_span(diary@bookings);
            if (at >= len(rooms)) {
                return Option<Period>::None;
            } else {
            };
            let room = read(element(rooms, at));
            let first = room@first;
            let count = room@count;
            if (first > len(all)) {
                return Option<Period>::None;
            } else {
            };
            if (count <= len(all) - first) {
                gap_from(subspan(all, first, count), earliest, minutes)
            } else {
                Option<Period>::None
            }
        },
    }
}

fn booked_minutes(bookings: span<read,Booking>) -> u32 {
    loop (i = usize(0), minutes = u32(0)) {
        if (i < len(bookings)) {
            let booking = read(element(bookings, i));
            let start = booking@start;
            let end = booking@end;
            let length = if (end >= start) { end - start } else { u32(0) };
            if (minutes <= u32(4294967295) - length) {
                continue(i + usize(1), minutes + length);
            } else {
                return minutes;
            }
        } else {
            return minutes;
        }
    }
}

fn permille_used(minutes: u32) -> u32 {
    let day = close_time() - open_time();
    if (day == u32(0) || minutes > u32(40000000)) {
        u32(0)
    } else {
        minutes * u32(1000) / day
    }
}

fn write_usage(diary: ref<read,Diary>, usage: span<write,u32>) -> usize {
    let rooms = array_span(diary@rooms);
    let all = array_span(diary@bookings);
    let room_count = read(diary@room_count);
    loop (i = usize(0)) {
        if (i < room_count && i < len(rooms) && i < len(usage)) {
            let room = read(element(rooms, i));
            let first = room@first;
            let count = room@count;
            if (first > len(all)) {
                return i;
            } else {
            };
            if (count > len(all) - first) {
                return i;
            } else {
            };
            store(element(usage, i), permille_used(booked_minutes(subspan(all, first, count))));
            continue(i + usize(1));
        } else {
            return i;
        }
    }
}

fn booked_id(result: BookingResult) -> u32 {
    match result {
        Booked(id) => { id },
        Overlaps(_) => { u32(0) },
        BadPeriod => { u32(0) },
        UnknownRoom => { u32(0) },
        RoomFull => { u32(0) },
        TooManyPeople => { u32(0) },
    }
}

fn failure_kind(result: BookingResult) -> u8 {
    match result {
        Booked(_) => { u8(0) },
        Overlaps(_) => { u8(1) },
        BadPeriod => { u8(2) },
        UnknownRoom => { u8(3) },
        RoomFull => { u8(4) },
        TooManyPeople => { u8(5) },
    }
}

fn check_booking(diary: ref<write,Diary>) -> unit {
    let first = booked_id(book(diary, u32(101), u32(4), u32(600), u32(660)));
    assert(first == u32(1));
    let second = booked_id(book(diary, u32(101), u32(4), u32(540), u32(570)));
    assert(second == u32(2));
    let third = booked_id(book(diary, u32(101), u32(4), u32(660), u32(720)));
    assert(third == u32(3));
    match book(diary, u32(101), u32(4), u32(650), u32(700)) {
        Booked(_) => { assert(false) },
        Overlaps(conflict) => {
            assert(conflict@id == u32(1));
            assert(conflict@start == u32(600));
            assert(conflict@end == u32(660))
        },
        BadPeriod => { assert(false) },
        UnknownRoom => { assert(false) },
        RoomFull => { assert(false) },
        TooManyPeople => { assert(false) },
    };
    let early = failure_kind(book(diary, u32(101), u32(4), u32(500), u32(560)));
    assert(early == u8(2));
    let backwards = failure_kind(book(diary, u32(101), u32(4), u32(700), u32(600)));
    assert(backwards == u8(2));
    let unknown = failure_kind(book(diary, u32(999), u32(4), u32(600), u32(700)));
    assert(unknown == u8(3));
    let other_room = booked_id(book(diary, u32(202), u32(4), u32(540), u32(1080)));
    assert(other_room == u32(4));
    let fourth = booked_id(book(diary, u32(101), u32(4), u32(800), u32(860)));
    assert(fourth == u32(5));
    let full = failure_kind(book(diary, u32(101), u32(4), u32(900), u32(960)));
    assert(full == u8(4));
}

fn check_gaps(diary: ref<write,Diary>) -> unit {
    match find_gap(diary, u32(101), u32(540), u32(60)) {
        None => { assert(false) },
        Some(period) => {
            assert(period@start == u32(720));
            assert(period@end == u32(780))
        },
    };
    match cancel(diary, u32(1)) {
        Cancelled(period) => {
            assert(period@start == u32(600));
            assert(period@end == u32(660))
        },
        NotFound => { assert(false) },
    };
    match find_gap(diary, u32(101), u32(540), u32(60)) {
        None => { assert(false) },
        Some(period) => {
            assert(period@start == u32(570));
            assert(period@end == u32(630))
        },
    };
    let whole_day_taken = match find_gap(diary, u32(202), u32(540), u32(15)) {
        None => { true },
        Some(_) => { false },
    };
    assert(whole_day_taken);
    let gone = match cancel(diary, u32(1)) {
        Cancelled(_) => { false },
        NotFound => { true },
    };
    assert(gone);
}

fn suggested(diary: ref<read,Diary>, people: u32, start: u32, end: u32) -> u32 {
    match smallest_free_room(diary, people, Period { start: start, end: end }) {
        None => { u32(0) },
        Some(code) => { code },
    }
}

fn check_people(diary: ref<write,Diary>) -> unit {
    let crowded = failure_kind(book(diary, u32(101), u32(9), u32(900), u32(960)));
    assert(crowded == u8(5));
    let small = suggested(diary, u32(5), u32(570), u32(600));
    assert(small == u32(101));
    let larger = suggested(diary, u32(10), u32(570), u32(600));
    assert(larger == u32(303));
    let busy = suggested(diary, u32(8), u32(700), u32(710));
    assert(busy == u32(303));
    let nowhere = suggested(diary, u32(13), u32(570), u32(600));
    assert(nowhere == u32(0));
}

fn check_usage(diary: ref<read,Diary>) -> unit {
    let usage = Array<u32,3>{u32(9999), u32(9999), u32(9999)};
    let written = loan_write(usage) { |w| write_usage(diary, array_span(w)) };
    assert(written == usize(3));
    loan_read(usage) { |r|
        let rows = array_span(r);
        let first = read(element(rows, usize(0)));
        assert(first == u32(277));
        let second = read(element(rows, usize(1)));
        assert(second == u32(1000));
        let third = read(element(rows, usize(2)));
        assert(third == u32(0));
    }
}

fn run_day(diary: ref<write,Diary>) -> unit {
    let first = add_room(diary, u32(101), u32(8));
    let second = add_room(diary, u32(202), u32(20));
    let third = add_room(diary, u32(303), u32(12));
    assert(first && second && third);
    let extra = add_room(diary, u32(404), u32(30));
    assert(!extra);
    check_booking(diary);
    check_gaps(diary);
    check_people(diary);
    check_usage(diary);
}

fn main() -> unit {
    match open_diary(usize(3), usize(4)) {
        None => { unit },
        Some(diary) => {
            loan_write(diary) { |w| run_day(w) };
            assert(diary@next_id == u32(6));
            close_diary(diary)
        },
    }
}
