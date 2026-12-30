struct Index { primary: HeapArray<u8>, reverse: HeapArray<u8> }
struct Reply { status: u8, key: u8, tag: u8, value: u8 }
struct Edit { operation: u8, key: u8, tag: u8, value: u8, prior: u8, other: u8 }

fn failure(status: u8) -> Reply {
    Reply { status: status, key: u8(0), tag: u8(0), value: u8(0) }
}

fn lookup(primary: span<read,u8>, key: u8) -> Reply {
    if (key >= u8(16) || len(primary) < usize(32)) { return failure(u8(2)); } else { unit };
    let i = usize(key);
    let encoded = read(element(primary, i));
    if (encoded == u8(0)) { return failure(u8(1)); } else { unit };
    if (encoded > u8(16)) { return failure(u8(2)); } else { unit };
    let value = read(element(primary, usize(16) + i));
    Reply { status: u8(0), key: key, tag: encoded - u8(1), value: value }
}

fn lookup_tag(primary: span<read,u8>, reverse: span<read,u8>, tag: u8) -> Reply {
    if (tag >= u8(16) || len(reverse) < usize(16)) { return failure(u8(2)); } else { unit };
    let encoded = read(element(reverse, usize(tag)));
    if (encoded == u8(0)) { return failure(u8(1)); } else { unit };
    if (encoded > u8(16)) { return failure(u8(2)); } else { unit };
    let current = lookup(primary, encoded - u8(1));
    if (current@status == u8(0) && current@tag == tag) { current } else { failure(u8(1)) }
}

fn apply(primary: span<write,u8>, reverse: span<write,u8>, edit: Edit) -> bool {
    if (len(primary) != usize(32) || len(reverse) != usize(16) ||
        edit@key >= u8(16) || edit@tag >= u8(16) || edit@prior > u8(16)) {
        return false;
    } else { unit };
    let i = usize(edit@key);
    if (edit@operation == u8(2)) {
        if (edit@other >= u8(16) || edit@prior == u8(0)) { return false; } else { unit };
        store(element(primary, i), edit@tag + u8(1));
        store(element(primary, usize(edit@other)), edit@prior);
        store(element(reverse, usize(edit@tag)), edit@key + u8(1));
        store(element(reverse, usize(edit@prior - u8(1))), edit@other + u8(1));
        return true;
    } else { unit };
    if (edit@prior != u8(0)) {
        store(element(reverse, usize(edit@prior - u8(1))), u8(0));
    } else { unit };
    if (edit@operation == u8(0)) {
        store(element(primary, i), edit@tag + u8(1));
        store(element(primary, usize(16) + i), edit@value);
        store(element(reverse, usize(edit@tag)), edit@key + u8(1));
    } else {
        store(element(primary, i), u8(0));
        store(element(primary, usize(16) + i), u8(0));
    };
    true
}

fn run_edit(index: ref<write,Index>, edit: Edit) -> bool {
    match try_heap_array<u8>(usize(32)) {
        None => { false },
        Some(scratch_primary) => {
            match try_heap_array<u8>(usize(16)) {
                None => { release_heap(scratch_primary); false },
                Some(scratch_reverse) => {
                    let prepared = loan_write(scratch_primary) { |left|
                        loan_write(scratch_reverse) { |right|
                            let a = array_span(left);
                            let b = array_span(right);
                            let primary = array_span(index@primary);
                            let reverse = array_span(index@reverse);
                            if (len(a) == usize(32) && len(b) == usize(16) &&
                                len(primary) == usize(32) && len(reverse) == usize(16)) {
                                copy_elements(a, primary);
                                copy_elements(b, reverse);
                                apply(a, b, edit)
                            } else { false }
                        }
                    };
                    let committed = if (prepared) {
                        loan_read(scratch_primary) { |left|
                            loan_read(scratch_reverse) { |right|
                                let a = array_span(left);
                                let b = array_span(right);
                                let primary = array_span(index@primary);
                                let reverse = array_span(index@reverse);
                                if (len(a) == usize(32) && len(b) == usize(16) &&
                                    len(primary) == usize(32) && len(reverse) == usize(16)) {
                                    copy_elements(primary, a);
                                    copy_elements(reverse, b);
                                    true
                                } else { false }
                            }
                        }
                    } else { false };
                    release_heap(scratch_reverse);
                    release_heap(scratch_primary);
                    committed
                },
            }
        },
    }
}

fn put(index: ref<write,Index>, key: u8, tag: u8, value: u8) -> Reply {
    if (key >= u8(16) || tag >= u8(16)) { return failure(u8(2)); } else { unit };
    let prior = {
        let primary = array_span(index@primary);
        if (len(primary) != usize(32)) { return failure(u8(2)); } else { unit };
        read(element(primary, usize(key)))
    };
    let occupied = {
        let reverse = array_span(index@reverse);
        if (len(reverse) != usize(16)) { return failure(u8(2)); } else { unit };
        read(element(reverse, usize(tag)))
    };
    if (occupied != u8(0) && occupied != key + u8(1)) {
        return failure(u8(4));
    } else { unit };
    let operation = Edit { operation: u8(0), key: key, tag: tag, value: value, prior: prior,
                           other: u8(0) };
    if (run_edit(index, operation)) {
        Reply { status: u8(0), key: key, tag: tag, value: value }
    } else { failure(u8(3)) }
}

fn remove(index: ref<write,Index>, key: u8) -> Reply {
    let current = { lookup(array_span(index@primary), key) };
    if (current@status != u8(0)) { return current; } else { unit };
    if (current@tag >= u8(16)) { return failure(u8(2)); } else { unit };
    let operation = Edit {
        operation: u8(1), key: key, tag: current@tag, value: u8(0),
        prior: current@tag + u8(1), other: u8(0),
    };
    if (run_edit(index, operation)) { current } else { failure(u8(3)) }
}

fn add_value(index: ref<write,Index>, key: u8, delta: u8) -> Reply {
    let current = { lookup(array_span(index@primary), key) };
    if (current@status != u8(0)) { return current; } else { unit };
    let total = u16(current@value) + u16(delta);
    if (total > u16(255)) { return failure(u8(2)); } else { unit };
    put(index, key, current@tag, u8(total))
}

fn swap_tags(index: ref<write,Index>, a: u8, b: u8) -> Reply {
    if (a >= u8(16) || b >= u8(16)) { return failure(u8(2)); } else { unit };
    let left = { lookup(array_span(index@primary), a) };
    if (left@status != u8(0)) { return left; } else { unit };
    let right = { lookup(array_span(index@primary), b) };
    if (right@status != u8(0)) { return right; } else { unit };
    if (a == b) { return left; } else { unit };
    if (left@tag >= u8(16) || right@tag >= u8(16)) { return failure(u8(2)); } else { unit };
    let operation = Edit { operation: u8(2), key: a, tag: right@tag, value: left@value,
                           prior: left@tag + u8(1), other: b };
    if (run_edit(index, operation)) {
        Reply { status: u8(0), key: a, tag: right@tag, value: left@value }
    } else { failure(u8(3)) }
}

fn command(index: ref<write,Index>, operation: u8, a: u8, b: u8, value: u8) -> Reply {
    if (operation == u8(0)) { return put(index, a, b, value); } else { unit };
    if (operation == u8(1)) { return remove(index, a); } else { unit };
    if (operation == u8(2)) { return lookup(array_span(index@primary), a); } else { unit };
    if (operation == u8(3)) {
        return lookup_tag(array_span(index@primary), array_span(index@reverse), a);
    } else { unit };
    if (operation == u8(4)) { return add_value(index, a, value); } else { unit };
    if (operation == u8(5)) { return swap_tags(index, a, b); } else { unit };
    failure(u8(2))
}

fn execute(index: ref<write,Index>, commands: span<read,u8>, results: span<write,u8>) -> unit {
    loop (pos = usize(0)) {
        if (pos > len(commands) || pos > len(results)) { break unit; } else { unit };
        if (len(commands) - pos < usize(4) || len(results) - pos < usize(4)) {
            break unit;
        } else { unit };
        let input = subspan(commands, pos, usize(4));
        let output = subspan(results, pos, usize(4));
        let operation = read(element(input, usize(0)));
        let a = read(element(input, usize(1)));
        let b = read(element(input, usize(2)));
        let value = read(element(input, usize(3)));
        let reply = command(index, operation, a, b, value);
        store(element(output, usize(0)), reply@status);
        store(element(output, usize(1)), reply@key);
        store(element(output, usize(2)), reply@tag);
        store(element(output, usize(3)), reply@value);
        continue(pos + usize(4));
    }
}

export(c) fn run_index(nonnull commands: span<read,u8>, nonnull results: span<write,u8>) -> i32 {
    let n = len(commands);
    if (n > usize(256) || n % usize(4) != usize(0) || len(results) < n) {
        return i32(2);
    } else { unit };
    if (n == usize(0)) { return i32(0); } else { unit };
    match try_heap_array<u8>(usize(32)) {
        None => { i32(3) },
        Some(primary) => {
            match try_heap_array<u8>(usize(16)) {
                None => { release_heap(primary); i32(3) },
                Some(reverse) => {
                    let index = Index { primary: primary, reverse: reverse };
                    loan_write(index) { |state| execute(state, commands, results) };
                    let Index { primary: last_primary, reverse: last_reverse } = index;
                    release_heap(last_reverse);
                    release_heap(last_primary);
                    i32(0)
                },
            }
        },
    }
}
