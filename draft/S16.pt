struct Slot { state: u8, key: u32, value: u32 }

fn hash(key: u32) -> usize {
    usize(m32(usize(key)) * m32(2654435761))
}

fn find(table: span<read,Slot>, key: u32) -> Option<usize> {
    let size = len(table);
    if (size == usize(0)) {
        return Option<usize>::None;
    } else { };
    loop (at = hash(key) % size, tried = usize(0)) {
        if (tried == size) {
            break Option<usize>::None;
        } else { };
        let slot = read(element(table, at));
        if (slot@state == u8(0)) {
            break Option<usize>::None;
        } else { };
        if (slot@state == u8(1) && slot@key == key) {
            break Option<usize>::Some(at);
        } else { };
        continue({ at + usize(1) } % size, tried + usize(1));
    }
}

fn free_place(table: span<read,Slot>, key: u32) -> Option<usize> {
    let size = len(table);
    if (size == usize(0)) {
        return Option<usize>::None;
    } else { };
    loop (at = hash(key) % size, tried = usize(0)) {
        if (tried == size) {
            break Option<usize>::None;
        } else { };
        let slot = element(table, at);
        if (read(slot@state) == u8(1)) {
            continue({ at + usize(1) } % size, tried + usize(1));
        } else {
            break Option<usize>::Some(at);
        }
    }
}

fn put(table: span<write,Slot>, key: u32, value: u32) -> bool {
    let place = match find(table, key) {
        Some(at) => { Option<usize>::Some(at) },
        None => { free_place(table, key) },
    };
    match place {
        None => { false },
        Some(at) => {
            if (at < len(table)) {
                store(element(table, at), Slot { state: u8(1), key: key, value: value });
                true
            } else {
                false
            }
        },
    }
}

fn get(table: span<read,Slot>, key: u32) -> Option<u32> {
    match find(table, key) {
        None => { Option<u32>::None },
        Some(at) => {
            if (at < len(table)) {
                let slot = read(element(table, at));
                Option<u32>::Some(slot@value)
            } else {
                Option<u32>::None
            }
        },
    }
}

fn remove(table: span<write,Slot>, key: u32) -> bool {
    match find(table, key) {
        None => { false },
        Some(at) => {
            if (at < len(table)) {
                let slot = element(table, at);
                store(slot@state, u8(2));
                true
            } else {
                false
            }
        },
    }
}

fn fill_squares(table: span<write,Slot>, count: u32) -> u32 {
    loop (key = u32(0), stored = u32(0)) {
        if (key < count && key < u32(65536)) {
            if (put(table, key, key * key)) {
                continue(key + u32(1), stored + u32(1));
            } else {
                break stored;
            }
        } else {
            break stored;
        }
    }
}

fn or_missing(found: Option<u32>) -> u32 {
    match found {
        None => { u32(999999) },
        Some(v) => { v },
    }
}

fn main() -> unit {
    match try_heap_array<Slot>(usize(13)) {
        None => { unit },
        Some(table) => {
            let stored = loan_write(table) { |w| fill_squares(array_span(w), u32(20)) };
            let nine = loan_read(table) { |r| or_missing(get(array_span(r), u32(9))) };
            let gone = loan_write(table) { |w| remove(array_span(w), u32(9)) };
            let after = loan_read(table) { |r| or_missing(get(array_span(r), u32(9))) };
            let reused = loan_write(table) { |w| put(array_span(w), u32(100), u32(7)) };
            let hundred = loan_read(table) { |r| or_missing(get(array_span(r), u32(100))) };
            let twelve = loan_read(table) { |r| or_missing(get(array_span(r), u32(12))) };
            release_heap(table);
            assert(stored == u32(13));
            assert(nine == u32(81));
            assert(gone);
            assert(after == u32(999999));
            assert(reused);
            assert(hundred == u32(7));
            assert(twelve == u32(144));
        },
    }
}
