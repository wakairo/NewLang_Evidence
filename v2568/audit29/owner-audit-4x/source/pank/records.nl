struct Index {
    primary: HeapArray<u8>,
    reverse: HeapArray<u8>,
}

struct Reply {
    status: u8,
    key: u8,
    tag: u8,
    value: u8,
}

struct Command {
    operation: u8,
    key: u8,
    argument: u8,
    value: u8,
}

struct Edit {
    operation: u8,
    key: u8,
    tag: u8,
    value: u8,
    prior: u8,
    other: u8,
}

struct LocalPlan {
    reply: Reply,
    edit: Edit,
    writes: bool,
}

struct Plan {
    reply: Reply,
    first: Edit,
    second: Edit,
    writes_a: bool,
    writes_b: bool,
    selected_b: bool,
}

fn record(key: u8, tag: u8, value: u8) -> Reply {
    Reply {
        status: u8(0),
        key: key,
        tag: tag,
        value: value,
    }
}

fn failure(status: u8) -> Reply {
    Reply {
        status: status,
        key: u8(0),
        tag: u8(0),
        value: u8(0),
    }
}

fn blank_edit() -> Edit {
    Edit {
        operation: u8(0),
        key: u8(0),
        tag: u8(0),
        value: u8(0),
        prior: u8(0),
        other: u8(0),
    }
}

fn keep(reply: Reply) -> LocalPlan {
    LocalPlan {
        reply: reply,
        edit: blank_edit(),
        writes: false,
    }
}

fn local_write(reply: Reply, edit: Edit) -> LocalPlan {
    LocalPlan {
        reply: reply,
        edit: edit,
        writes: true,
    }
}

fn no_writes(reply: Reply, selected_b: bool) -> Plan {
    Plan {
        reply: reply,
        first: blank_edit(),
        second: blank_edit(),
        writes_a: false,
        writes_b: false,
        selected_b: selected_b,
    }
}

fn pair_reject(status: u8) -> Plan {
    no_writes(failure(status), false)
}

fn update_record(key: u8, tag: u8, value: u8, prior: u8) -> Edit {
    Edit {
        operation: u8(0),
        key: key,
        tag: tag,
        value: value,
        prior: prior,
        other: u8(0),
    }
}

fn delete_record(prior: Reply) -> Edit {
    if (prior@tag >= u8(16)) {
        return blank_edit();
    } else { unit };
    Edit {
        operation: u8(1),
        key: prior@key,
        tag: prior@tag,
        value: u8(0),
        prior: prior@tag + u8(1),
        other: u8(0),
    }
}

fn lookup(primary: span<read,u8>, key: u8) -> Reply {
    if (key >= u8(16) || len(primary) < usize(32)) {
        return failure(u8(2));
    } else { unit };
    let index = usize(key);
    let encoded = read(element(primary, index));
    if (encoded == u8(0)) {
        return failure(u8(1));
    } else { unit };
    if (encoded > u8(16)) {
        return failure(u8(2));
    } else { unit };
    let value = read(element(primary, usize(16) + index));
    record(key, encoded - u8(1), value)
}

fn tag_owner(reverse: span<read,u8>, tag: u8) -> u8 {
    if (tag >= u8(16) || len(reverse) < usize(16)) {
        return u8(17);
    } else { unit };
    read(element(reverse, usize(tag)))
}

fn lookup_tag(primary: span<read,u8>, reverse: span<read,u8>, tag: u8) -> Reply {
    let encoded = tag_owner(reverse, tag);
    if (encoded == u8(0)) {
        return failure(u8(1));
    } else { unit };
    if (encoded > u8(16)) {
        return failure(u8(2));
    } else { unit };
    let current = lookup(primary, encoded - u8(1));
    if (current@status == u8(0) && current@tag == tag) {
        current
    } else {
        failure(u8(1))
    }
}

fn key_tag(primary: span<read,u8>, key: u8) -> u8 {
    if (key >= u8(16) || len(primary) < usize(32)) {
        return u8(17);
    } else { unit };
    read(element(primary, usize(key)))
}

fn key_reply(index: ref<write,Index>, key: u8) -> Reply {
    lookup(array_span(index@primary), key)
}

fn tag_reply(index: ref<write,Index>, tag: u8) -> Reply {
    lookup_tag(array_span(index@primary), array_span(index@reverse), tag)
}

fn owner_at(index: ref<write,Index>, tag: u8) -> u8 {
    tag_owner(array_span(index@reverse), tag)
}

fn tag_at(index: ref<write,Index>, key: u8) -> u8 {
    key_tag(array_span(index@primary), key)
}

fn query(index: ref<write,Index>, kind: u8, key: u8) -> Reply {
    if (kind == u8(0)) {
        key_reply(index, key)
    } else {
        tag_reply(index, key)
    }
}

fn local_put(index: ref<write,Index>, key: u8, tag: u8, value: u8) -> LocalPlan {
    if (key >= u8(16) || tag >= u8(16)) {
        return keep(failure(u8(2)));
    } else { unit };
    let prior = tag_at(index, key);
    let occupied = owner_at(index, tag);
    if (prior > u8(16) || occupied > u8(16)) {
        return keep(failure(u8(2)));
    } else { unit };
    if (occupied != u8(0) && occupied != key + u8(1)) {
        return keep(failure(u8(4)));
    } else { unit };
    local_write(record(key, tag, value), update_record(key, tag, value, prior))
}

fn local_delete(index: ref<write,Index>, key: u8) -> LocalPlan {
    let prior = key_reply(index, key);
    if (prior@status != u8(0)) {
        return keep(prior);
    } else { unit };
    local_write(prior, delete_record(prior))
}

fn local_add(index: ref<write,Index>, key: u8, increment: u8) -> LocalPlan {
    let prior = key_reply(index, key);
    if (prior@status != u8(0)) {
        return keep(prior);
    } else { unit };
    let total = u16(prior@value) + u16(increment);
    if (total > u16(255)) {
        return keep(failure(u8(2)));
    } else { unit };
    local_put(index, key, prior@tag, u8(total))
}

fn local_swap(index: ref<write,Index>, first: u8, second: u8) -> LocalPlan {
    if (first >= u8(16) || second >= u8(16)) {
        return keep(failure(u8(2)));
    } else { unit };
    let left = key_reply(index, first);
    if (left@status != u8(0)) {
        return keep(left);
    } else { unit };
    let right = key_reply(index, second);
    if (right@status != u8(0)) {
        return keep(right);
    } else { unit };
    if (first == second) {
        return keep(left);
    } else { unit };
    if (left@tag >= u8(16) || right@tag >= u8(16)) {
        return keep(failure(u8(2)));
    } else { unit };
    let edit = Edit {
        operation: u8(2),
        key: first,
        tag: right@tag,
        value: left@value,
        prior: left@tag + u8(1),
        other: second,
    };
    local_write(record(first, right@tag, left@value), edit)
}

fn local_plan(index: ref<write,Index>, kind: u8, command: Command) -> LocalPlan {
    if (kind == u8(0)) {
        return local_put(index, command@key, command@argument, command@value);
    } else { unit };
    if (kind == u8(1)) {
        return local_delete(index, command@key);
    } else { unit };
    if (kind == u8(2)) {
        return keep(key_reply(index, command@key));
    } else { unit };
    if (kind == u8(3)) {
        return keep(tag_reply(index, command@key));
    } else { unit };
    if (kind == u8(4)) {
        return local_add(index, command@key, command@value);
    } else { unit };
    if (kind == u8(5)) {
        return local_swap(index, command@key, command@argument);
    } else { unit };
    keep(failure(u8(2)))
}
