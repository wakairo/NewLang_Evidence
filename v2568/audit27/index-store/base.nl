struct Reply { status: u8, key: u8, tag: u8, value: u8 }
struct Edit { operation: u8, key: u8, tag: u8, value: u8, prior: u8 }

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

fn run_edit(primary: span<write,u8>, reverse: span<write,u8>, edit: Edit) -> bool {
    if (len(primary) != usize(32) || len(reverse) != usize(16)) { return false; } else { unit };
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
                            if (len(a) == usize(32) && len(b) == usize(16)) {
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
                                if (len(a) == usize(32) && len(b) == usize(16)) {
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
fn put(primary: span<write,u8>, reverse: span<write,u8>, key: u8, tag: u8, value: u8) -> Reply {
    if (key >= u8(16) || tag >= u8(16) ||
        len(primary) != usize(32) || len(reverse) != usize(16)) {
        return failure(u8(2));
    } else { unit };
    let prior = read(element(primary, usize(key)));
    let occupied = read(element(reverse, usize(tag)));
    if (occupied != u8(0) && occupied != key + u8(1)) {
        return failure(u8(4));
    } else { unit };
    let operation = Edit { operation: u8(0), key: key, tag: tag, value: value, prior: prior };
    if (run_edit(primary, reverse, operation)) {
        Reply { status: u8(0), key: key, tag: tag, value: value }
    } else { failure(u8(3)) }
}

fn remove(primary: span<write,u8>, reverse: span<write,u8>, key: u8) -> Reply {
    let current = lookup(primary, key);
    if (current@status != u8(0)) { return current; } else { unit };
    if (current@tag >= u8(16)) { return failure(u8(2)); } else { unit };
    let operation = Edit {
        operation: u8(1), key: key, tag: current@tag, value: u8(0), prior: current@tag + u8(1),
    };
    if (run_edit(primary, reverse, operation)) { current } else { failure(u8(3)) }
}

fn command(primary: span<write,u8>, reverse: span<write,u8>, operation: u8,
           a: u8, b: u8, value: u8) -> Reply {
    if (operation == u8(0)) { return put(primary, reverse, a, b, value); } else { unit };
    if (operation == u8(1)) { return remove(primary, reverse, a); } else { unit };
    if (operation == u8(2)) { return lookup(primary, a); } else { unit };
    if (operation == u8(3)) { return lookup_tag(primary, reverse, a); } else { unit };
    failure(u8(2))
}

fn execute(primary: span<write,u8>, reverse: span<write,u8>,
           commands: span<read,u8>, results: span<write,u8>) -> unit {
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
        let reply = command(primary, reverse, operation, a, b, value);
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
                    loan_write(primary) { |a|
                        loan_write(reverse) { |b|
                            execute(array_span(a), array_span(b), commands, results)
                        }
                    };
                    release_heap(reverse);
                    release_heap(primary);
                    i32(0)
                },
            }
        },
    }
}
