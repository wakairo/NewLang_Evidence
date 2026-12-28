fn ahead_of(first: usize, by: usize, room: usize) -> usize {
    if (first >= room || by >= room) { return usize(0); } else { };
    let gap = room - first;
    if (by >= gap) { by - gap } else { first + by }
}
fn push(events: span<write,Event>, cursor: ref<write,Cursor>, e: Event) -> bool {
    let Cursor { first, count } = read(cursor);
    let room = len(events);
    if (first >= room) { return false; } else { };
    if (count > room) { return false; } else { };
    let full = count == room;
    let at = if (full) { first } else { ahead_of(first, count, room) };
    if (at >= room) { return false; } else { };
    store(element(events, at), e);
    if (full) {
        let next = if (first + usize(1) == room) { usize(0) } else { first + usize(1) };
        store(cursor, Cursor { first: next, count: count });
    } else {
        store(cursor@count, count + usize(1));
    };
    true
}
fn newest(events: span<read,Event>, cursor: Cursor, back: usize) -> Option<Event> {
    let Cursor { first, count } = cursor;
    let room = len(events);
    if (first >= room) { return Option<Event>::None; } else { };
    if (count > room) { return Option<Event>::None; } else { };
    if (back >= count) { return Option<Event>::None; } else { };
    let at = ahead_of(first, count - back - usize(1), room);
    if (at >= room) { return Option<Event>::None; } else { };
    Option<Event>::Some(read(element(events, at)))
}
