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

fn is_query(operation: u8) -> bool {
    operation == u8(2) || operation == u8(3) ||
    operation == u8(130) || operation == u8(131) ||
    operation == u8(8) || operation == u8(9)
}

fn select_plan(a: ref<write,Index>, b: ref<write,Index>, kind: u8,
               key: u8, selector: u8) -> Plan {
    if (key >= u8(16) || selector > u8(3)) {
        return pair_reject(u8(2));
    } else { unit };
    if (selector == u8(0)) {
        return no_writes(query(a, kind, key), false);
    } else { unit };
    if (selector == u8(1)) {
        return no_writes(query(b, kind, key), true);
    } else { unit };
    if (selector == u8(2)) {
        let first = query(a, kind, key);
        if (first@status == u8(1)) {
            return no_writes(query(b, kind, key), true);
        } else { unit };
        return no_writes(first, false);
    } else { unit };
    let first = query(b, kind, key);
    if (first@status == u8(1)) {
        return no_writes(query(a, kind, key), false);
    } else { unit };
    no_writes(first, true)
}

fn move_or_copy(source: ref<write,Index>, destination: ref<write,Index>,
                from: u8, to: u8, moving: bool) -> Plan {
    if (from >= u8(16) || to >= u8(16)) {
        return pair_reject(u8(2));
    } else { unit };
    let original = key_reply(source, from);
    if (original@status != u8(0)) {
        return no_writes(original, false);
    } else { unit };
    let key_taken = tag_at(destination, to);
    let tag_taken = owner_at(destination, original@tag);
    if (key_taken != u8(0) || tag_taken != u8(0)) {
        return pair_reject(u8(4));
    } else { unit };
    let landed = record(to, original@tag, original@value);
    let insert = update_record(to, original@tag, original@value, u8(0));
    let remove = if (moving) { delete_record(original) } else { blank_edit() };
    Plan {
        reply: landed,
        first: remove,
        second: insert,
        writes_a: moving,
        writes_b: true,
        selected_b: false,
    }
}

fn reverse_direction(plan: Plan) -> Plan {
    Plan {
        reply: plan@reply,
        first: plan@second,
        second: plan@first,
        writes_a: plan@writes_b,
        writes_b: plan@writes_a,
        selected_b: false,
    }
}

fn exchange_plan(a: ref<write,Index>, b: ref<write,Index>, first: u8, second: u8) -> Plan {
    if (first >= u8(16) || second >= u8(16)) {
        return pair_reject(u8(2));
    } else { unit };
    let left = key_reply(a, first);
    if (left@status != u8(0)) {
        return no_writes(left, false);
    } else { unit };
    let right = key_reply(b, second);
    if (right@status != u8(0)) {
        return no_writes(right, false);
    } else { unit };
    let left_tag_owner = owner_at(a, right@tag);
    let right_tag_owner = owner_at(b, left@tag);
    let left_collision = left_tag_owner != u8(0) && left_tag_owner != first + u8(1);
    let right_collision = right_tag_owner != u8(0) && right_tag_owner != second + u8(1);
    if (left_collision || right_collision) {
        return pair_reject(u8(4));
    } else { unit };
    if (left@tag >= u8(16) || right@tag >= u8(16)) {
        return pair_reject(u8(2));
    } else { unit };
    let install_left = update_record(first, right@tag, right@value, left@tag + u8(1));
    let install_right = update_record(second, left@tag, left@value, right@tag + u8(1));
    Plan {
        reply: record(first, right@tag, right@value),
        first: install_left,
        second: install_right,
        writes_a: true,
        writes_b: true,
        selected_b: false,
    }
}

fn transfer_plan(a: ref<write,Index>, b: ref<write,Index>, first: u8,
                 second: u8, amount: u8) -> Plan {
    if (first >= u8(16) || second >= u8(16)) {
        return pair_reject(u8(2));
    } else { unit };
    let left = key_reply(a, first);
    if (left@status != u8(0)) {
        return no_writes(left, false);
    } else { unit };
    let right = key_reply(b, second);
    if (right@status != u8(0)) {
        return no_writes(right, false);
    } else { unit };
    let total = u16(right@value) + u16(amount);
    if (amount > left@value || total > u16(255) ||
        left@tag >= u8(16) || right@tag >= u8(16)) {
        return pair_reject(u8(2));
    } else { unit };
    let debit = update_record(first, left@tag, left@value - amount, left@tag + u8(1));
    let credit = update_record(second, right@tag, u8(total), right@tag + u8(1));
    Plan {
        reply: record(second, right@tag, u8(total)),
        first: debit,
        second: credit,
        writes_a: true,
        writes_b: true,
        selected_b: false,
    }
}

fn two_bank_plan(a: ref<write,Index>, b: ref<write,Index>, command: Command) -> Plan {
    let operation = command@operation;
    if (operation == u8(6) || operation == u8(10)) {
        return move_or_copy(a, b, command@key, command@argument, operation == u8(6));
    } else { unit };
    if (operation == u8(7) || operation == u8(11)) {
        let moved = move_or_copy(b, a, command@key, command@argument, operation == u8(7));
        return reverse_direction(moved);
    } else { unit };
    if (operation == u8(8) || operation == u8(9)) {
        return select_plan(a, b, operation - u8(8), command@key, command@argument);
    } else { unit };
    if (operation == u8(12)) {
        return exchange_plan(a, b, command@key, command@argument);
    } else { unit };
    if (operation == u8(13)) {
        return transfer_plan(a, b, command@key, command@argument, command@value);
    } else { unit };
    pair_reject(u8(2))
}

fn choose_plan(a: ref<write,Index>, b: ref<write,Index>, command: Command) -> Plan {
    let operation = command@operation;
    if (operation <= u8(5)) {
        let single = local_plan(a, operation, command);
        return Plan {
            reply: single@reply,
            first: single@edit,
            second: blank_edit(),
            writes_a: single@writes,
            writes_b: false,
            selected_b: false,
        };
    } else { unit };
    if (operation >= u8(128) && operation <= u8(133)) {
        let single = local_plan(b, operation - u8(128), command);
        return Plan {
            reply: single@reply,
            first: blank_edit(),
            second: single@edit,
            writes_a: false,
            writes_b: single@writes,
            selected_b: true,
        };
    } else { unit };
    two_bank_plan(a, b, command)
}

fn apply(primary: span<write,u8>, reverse: span<write,u8>, edit: Edit) -> bool {
    if (len(primary) != usize(32) || len(reverse) != usize(16) ||
        edit@key >= u8(16) || edit@tag >= u8(16) || edit@prior > u8(16)) {
        return false;
    } else { unit };
    let key = usize(edit@key);
    if (edit@operation == u8(2)) {
        if (edit@other >= u8(16) || edit@prior == u8(0)) {
            return false;
        } else { unit };
        store(element(primary, key), edit@tag + u8(1));
        store(element(primary, usize(edit@other)), edit@prior);
        store(element(reverse, usize(edit@tag)), edit@key + u8(1));
        store(element(reverse, usize(edit@prior - u8(1))), edit@other + u8(1));
        return true;
    } else { unit };
    if (edit@prior != u8(0)) {
        store(element(reverse, usize(edit@prior - u8(1))), u8(0));
    } else { unit };
    if (edit@operation == u8(0)) {
        store(element(primary, key), edit@tag + u8(1));
        store(element(primary, usize(16) + key), edit@value);
        store(element(reverse, usize(edit@tag)), edit@key + u8(1));
    } else {
        store(element(primary, key), u8(0));
        store(element(primary, usize(16) + key), u8(0));
    };
    true
}

fn copy_bank(destination: ref<write,Index>, source: ref<write,Index>) -> bool {
    let destination_primary = array_span(destination@primary);
    let destination_reverse = array_span(destination@reverse);
    let source_primary = array_span(source@primary);
    let source_reverse = array_span(source@reverse);
    if (len(destination_primary) != usize(32) || len(source_primary) != usize(32) ||
        len(destination_reverse) != usize(16) || len(source_reverse) != usize(16)) {
        return false;
    } else { unit };
    copy_elements(destination_primary, source_primary);
    copy_elements(destination_reverse, source_reverse);
    true
}

fn use_edit(stage: ref<write,Index>, edit: Edit) -> bool {
    apply(array_span(stage@primary), array_span(stage@reverse), edit)
}

fn apply_plan(a: ref<write,Index>, b: ref<write,Index>, plan: Plan) -> bool {
    if (plan@writes_a && !use_edit(a, plan@first)) {
        return false;
    } else { unit };
    if (plan@writes_b && !use_edit(b, plan@second)) {
        return false;
    } else { unit };
    true
}

fn run_edit(index: ref<write,Index>, edit: Edit) -> bool {
    match try_heap_array<u8>(usize(32)) {
        None => { false },
        Some(scratch_primary) => {
            match try_heap_array<u8>(usize(16)) {
                None => {
                    release_heap(scratch_primary);
                    false
                },
                Some(scratch_reverse) => {
                    let prepared = loan_write(scratch_primary) { |primary_write|
                        loan_write(scratch_reverse) { |reverse_write|
                            let primary = array_span(primary_write);
                            let reverse = array_span(reverse_write);
                            let from_primary = array_span(index@primary);
                            let from_reverse = array_span(index@reverse);
                            if (len(primary) == usize(32) && len(from_primary) == usize(32) &&
                                len(reverse) == usize(16) && len(from_reverse) == usize(16)) {
                                copy_elements(primary, from_primary);
                                copy_elements(reverse, from_reverse);
                                apply(primary, reverse, edit)
                            } else { false }
                        }
                    };
                    if (prepared) {
                        let prior_primary = replace(index@primary, scratch_primary);
                        let prior_reverse = replace(index@reverse, scratch_reverse);
                        release_heap(prior_reverse);
                        release_heap(prior_primary);
                        true
                    } else {
                        release_heap(scratch_reverse);
                        release_heap(scratch_primary);
                        false
                    }
                },
            }
        },
    }
}

struct Header {
    mode: u8,
    count: u8,
    expected: u8,
    options: u8,
}

struct Progress {
    status: u8,
    attempted: u8,
    writes: u8,
    write_a: bool,
    write_b: bool,
}

fn summary(status: u8) -> Progress {
    Progress {
        status: status,
        attempted: u8(0),
        writes: u8(0),
        write_a: false,
        write_b: false,
    }
}

fn header(input: span<read,u8>) -> Header {
    if (len(input) < usize(16)) {
        return Header {
            mode: u8(255),
            count: u8(255),
            expected: u8(0),
            options: u8(255),
        };
    } else { unit };
    Header {
        mode: read(element(input, usize(0))),
        count: read(element(input, usize(1))),
        expected: read(element(input, usize(2))),
        options: read(element(input, usize(3))),
    }
}

fn read_slot(input: span<read,u8>, offset: usize) -> Command {
    if (offset > len(input) || len(input) - offset < usize(4)) {
        return Command {
            operation: u8(255),
            key: u8(0),
            argument: u8(0),
            value: u8(0),
        };
    } else { unit };
    let source = subspan(input, offset, usize(4));
    Command {
        operation: read(element(source, usize(0))),
        key: read(element(source, usize(1))),
        argument: read(element(source, usize(2))),
        value: read(element(source, usize(3))),
    }
}

fn write_slot(out: span<write,u8>, offset: usize, reply: Reply) -> unit {
    if (offset > len(out) || len(out) - offset < usize(4)) {
        return unit;
    } else { unit };
    let destination = subspan(out, offset, usize(4));
    store(element(destination, usize(0)), reply@status);
    store(element(destination, usize(1)), reply@key);
    store(element(destination, usize(2)), reply@tag);
    store(element(destination, usize(3)), reply@value)
}

fn zero_slots(out: span<write,u8>) -> unit {
    let zero = failure(u8(0));
    write_slot(out, usize(4), zero);
    write_slot(out, usize(8), zero);
    write_slot(out, usize(12), zero)
}

fn publish_header(out: span<write,u8>, status: u8, attempted: u8,
                  revision: u8, committed_writes: u8) -> unit {
    if (len(out) < usize(16)) {
        return unit;
    } else { unit };
    store(element(out, usize(0)), status);
    store(element(out, usize(1)), attempted);
    store(element(out, usize(2)), revision);
    store(element(out, usize(3)), committed_writes)
}

fn permitted_read(input: span<read,u8>, count: u8) -> bool {
    if (count > u8(3)) {
        return false;
    } else { unit };
    let first = read_slot(input, usize(4));
    if (count >= u8(1) && !is_query(first@operation)) {
        return false;
    } else { unit };
    let second = read_slot(input, usize(8));
    if (count >= u8(2) && !is_query(second@operation)) {
        return false;
    } else { unit };
    let third = read_slot(input, usize(12));
    count < u8(3) || is_query(third@operation)
}

fn history_row(key: u8) -> usize {
    usize(32) + usize(key) * usize(31)
}

fn journal_read(history: span<write,u8>, position: usize) -> u8 {
    if (position < len(history)) { read(element(history, position)) } else { u8(0) }
}

fn journal_write(history: span<write,u8>, position: usize, value: u8) -> unit {
    if (position < len(history)) { store(element(history, position), value) } else { unit }
}

fn capture_pre_frame(a: ref<write,Index>, history: span<write,u8>) -> unit {
    if (len(history) >= usize(32)) {
        let primary = array_span(a@primary);
        if (len(primary) == usize(32)) {
            copy_elements(subspan(history, usize(0), usize(32)), primary);
        } else { unit };
    } else { unit }
}

fn add_predecessor(history: span<write,u8>, key: u8, old_tag: u8, old_value: u8) -> unit {
    if (u8(16) == u8(1) || key >= u8(16)) {
        return unit;
    } else { unit };
    let row = history_row(key);
    let used = journal_read(history, row);
    let retained = if (used < u8(15)) { used + u8(1) } else { u8(15) };
    loop (age = retained) {
        if (age < u8(2)) {
            break unit;
        } else { unit };
        let i = row + usize(1) + usize(2) * usize(age - u8(1));
        let old_i = row + usize(1) + usize(2) * usize(age - u8(2));
        let tag = journal_read(history, old_i);
        let value = journal_read(history, old_i + usize(1));
        journal_write(history, i, tag);
        journal_write(history, i + usize(1), value);
        continue(age - u8(1));
    };
    journal_write(history, row, retained);
    journal_write(history, row + usize(1), old_tag);
    journal_write(history, row + usize(2), if (old_tag == u8(0)) { u8(0) } else { old_value })
}

fn remember_published(a: ref<write,Index>, history: span<write,u8>) -> unit {
    let now = array_span(a@primary);
    if (len(now) != usize(32)) {
        return unit;
    } else { unit };
    loop (key = u8(0)) {
        if (key >= u8(16)) {
            break unit;
        } else { unit };
        let i = usize(key);
        let old_tag = journal_read(history, i);
        let old_value = journal_read(history, usize(16) + i);
        let tag = read(element(now, i));
        let value = read(element(now, usize(16) + i));
        if (old_tag != tag || { tag != u8(0) && old_value != value }) {
            add_predecessor(history, key, old_tag, old_value);
        } else { unit };
        continue(key + u8(1));
    }
}

fn historical_record(history: span<write,u8>, current: Reply, key: u8, age: u8) -> Reply {
    if (age == u8(0)) {
        return current;
    } else { unit };
    let row = history_row(key);
    if (age > journal_read(history, row)) {
        return failure(u8(1));
    } else { unit };
    let position = row + usize(1) + usize(2) * usize(age - u8(1));
    let tag = journal_read(history, position);
    if (tag == u8(0)) {
        return failure(u8(1));
    } else { unit };
    record(key, tag - u8(1), journal_read(history, position + usize(1)))
}

fn valid_header(config: Header) -> bool {
    if (config@mode > u8(7) || config@count > u8(3) || config@options > u8(1)) {
        return false;
    } else { unit };
    if (config@mode >= u8(6) &&
        { config@count != u8(0) || config@expected > u8(1) || config@options != u8(0) }) {
        return false;
    } else { unit };
    if (config@mode == u8(5) && config@expected / u8(16) >= u8(16)) {
        return false;
    } else { unit };
    config@mode != u8(0) || config@count == u8(1)
}

fn bump(revision: u8) -> u8 {
    if (revision == u8(255)) { u8(0) } else { revision + u8(1) }
}

fn after_command(prior: Progress, reply: Reply, plan: Plan, command: Command,
                 optional: bool) -> Progress {
    let allowed = optional && reply@status == u8(1) && is_query(command@operation);
    let success = reply@status == u8(0);
    let writes = if (success && { plan@writes_a || plan@writes_b }) { u8(1) } else { u8(0) };
    let status = if (allowed) { u8(0) } else { reply@status };
    let bounded = if (prior@writes < u8(3)) { prior@writes + writes } else { prior@writes };
    let attempted = if (prior@attempted < u8(3)) { prior@attempted + u8(1) } else { prior@attempted };
    Progress {
        status: status,
        attempted: attempted,
        writes: bounded,
        write_a: prior@write_a || { success && plan@writes_a },
        write_b: prior@write_b || { success && plan@writes_b },
    }
}

fn prepared_step(a: ref<write,Index>, b: ref<write,Index>, command: Command,
                 out: span<write,u8>, offset: usize, prior: Progress,
                 optional: bool, mutable: bool) -> Progress {
    let plan = choose_plan(a, b, command);
    let planned = plan@reply;
    let reply = if (planned@status != u8(0)) {
        plan@reply
    } else {
        if (plan@writes_a || plan@writes_b) {
            if (mutable && apply_plan(a, b, plan)) { plan@reply } else { failure(u8(2)) }
        } else { plan@reply }
    };
    write_slot(out, offset, reply);
    after_command(prior, reply, plan, command, optional)
}

fn sequence(a: ref<write,Index>, b: ref<write,Index>, input: span<read,u8>,
            out: span<write,u8>, count: u8, optional: bool, mutable: bool) -> Progress {
    let start = summary(u8(0));
    loop (slot = u8(0), state = start) {
        if (slot >= count || slot >= u8(3) || state@status != u8(0)) {
            break state;
        } else { unit };
        let offset = usize(4) + usize(slot) * usize(4);
        let command = read_slot(input, offset);
        let next = prepared_step(a, b, command, out, offset, state, optional, mutable);
        continue(slot + u8(1), next);
    }
}

fn direct_bank(index: ref<write,Index>, kind: u8, command: Command,
               out: span<write,u8>) -> Progress {
    let plan = local_plan(index, kind, command);
    let reply = if (plan@writes) {
        if (run_edit(index, plan@edit)) { plan@reply } else { failure(u8(3)) }
    } else { plan@reply };
    write_slot(out, usize(4), reply);
    let change = reply@status == u8(0) && plan@writes;
    Progress {
        status: reply@status,
        attempted: u8(1),
        writes: if (change) { u8(1) } else { u8(0) },
        write_a: false,
        write_b: false,
    }
}

fn direct_query(command: Command, plan: Plan, out: span<write,u8>) -> Progress {
    write_slot(out, usize(4), plan@reply);
    after_command(summary(u8(0)), plan@reply, plan, command, false)
}

fn commit_a(config: Header, result: Progress) -> bool {
    config@mode != u8(3) && result@status == u8(0) && result@write_a
}

fn commit_b(config: Header, result: Progress) -> bool {
    config@mode != u8(3) && result@status == u8(0) && result@write_b
}

fn revision_changes(config: Header, result: Progress) -> bool {
    config@mode != u8(3) && result@status == u8(0) && result@writes != u8(0)
}

fn checked_guard(done: Progress, config: Header, b: ref<write,Index>, a: ref<write,Index>, b_scratch: ref<write,Index>, a_scratch: ref<write,Index>, history: span<write,u8>) -> Progress {
    if (config@mode != u8(5) || done@status != u8(0)) {
        return done;
    } else { unit };
    let key = config@expected % u8(16);
    let age = config@expected / u8(16);
    let current = key_reply(a, key);
    let old_b = key_reply(b, key);
    let anchor = historical_record(history, current, key, age);
    let target = key_reply(b_scratch, key);
    let after_a = key_reply(a_scratch, key);
    if (done@write_a && done@write_b
        && old_b@status == u8(1)
        && anchor@status == u8(0) && target@status == u8(0) && anchor@value == target@value
        && after_a@status == u8(0) && current@status == u8(0) && current@value == after_a@value && current@tag == after_a@tag
        && anchor@tag == target@tag) {
        done
    } else {
        Progress {
            status: u8(4),
            attempted: done@attempted,
            writes: u8(0),
            write_a: false,
            write_b: false,
        }
    }
}


fn publish_history(config: Header, done: Progress, old_a: ref<write,Index>,
                   prepared_a: ref<write,Index>, history: span<write,u8>) -> Progress {
    if (config@mode != u8(5) || done@status != u8(0)) {
        return done;
    } else { unit };
    match try_heap_array<u8>(usize(32)) {
        None => {
            Progress {
                status: u8(3),
                attempted: done@attempted,
                writes: u8(0),
                write_a: false,
                write_b: false,
            }
        },
        Some(pending) => {
            loan_write(pending) { |delta|
                let packet = array_span(delta);
                capture_pre_frame(old_a, packet);
                if (len(history) >= usize(32)) {
                    copy_elements(subspan(history, usize(0), usize(32)), packet);
                } else { unit };
            };
            remember_published(prepared_a, history);
            release_heap(pending);
            done
        },
    }
}

fn staged(a: ref<write,Index>, b: ref<write,Index>, input: span<read,u8>,
          out: span<write,u8>, config: Header, history: span<write,u8>) -> Progress {
    match try_heap_array<u8>(usize(32)) {
        None => { summary(u8(3)) },
        Some(a_primary) => {
            match try_heap_array<u8>(usize(16)) {
                None => {
                    release_heap(a_primary);
                    summary(u8(3))
                },
                Some(a_reverse) => {
                    match try_heap_array<u8>(usize(32)) {
                        None => {
                            release_heap(a_reverse);
                            release_heap(a_primary);
                            summary(u8(3))
                        },
                        Some(b_primary) => {
                            match try_heap_array<u8>(usize(16)) {
                                None => {
                                    release_heap(b_primary);
                                    release_heap(a_reverse);
                                    release_heap(a_primary);
                                    summary(u8(3))
                                },
                                Some(b_reverse) => {
                                    let work_a = Index { primary: a_primary, reverse: a_reverse };
                                    let work_b = Index { primary: b_primary, reverse: b_reverse };
                                    let result = loan_write(work_a) { |a_scratch|
                                        loan_write(work_b) { |b_scratch|
                                            let copied_a = copy_bank(a_scratch, a);
                                            let copied_b = copy_bank(b_scratch, b);
                                            if (copied_a && copied_b) {
                                                let done = sequence(a_scratch, b_scratch, input, out,
                                                                    config@count, config@options == u8(1), true);
                                                let checked = checked_guard(done, config, b, a, b_scratch, a_scratch, history);
                                                publish_history(config, checked, a, a_scratch, history)
                                            } else { summary(u8(2)) }
                                        }
                                    };
                                    let adopt_a = commit_a(config, result);
                                    let adopt_b = commit_b(config, result);
                                    let Index { primary: next_a_primary, reverse: next_a_reverse } = work_a;
                                    let Index { primary: next_b_primary, reverse: next_b_reverse } = work_b;
                                    if (adopt_a) {
                                        let old_a_primary = replace(a@primary, next_a_primary);
                                        let old_a_reverse = replace(a@reverse, next_a_reverse);
                                        release_heap(old_a_reverse);
                                        release_heap(old_a_primary);
                                    } else {
                                        release_heap(next_a_reverse);
                                        release_heap(next_a_primary);
                                    };
                                    if (adopt_b) {
                                        let old_b_primary = replace(b@primary, next_b_primary);
                                        let old_b_reverse = replace(b@reverse, next_b_reverse);
                                        release_heap(old_b_reverse);
                                        release_heap(old_b_primary);
                                    } else {
                                        release_heap(next_b_reverse);
                                        release_heap(next_b_primary);
                                    };
                                    result
                                },
                            }
                        },
                    }
                },
            }
        },
    }
}

fn direct(a: ref<write,Index>, b: ref<write,Index>, input: span<read,u8>,
          out: span<write,u8>, config: Header, history: span<write,u8>) -> Progress {
    let command = read_slot(input, usize(4));
    let operation = command@operation;
    if (operation <= u8(5)) {
        return direct_bank(a, operation, command, out);
    } else { unit };
    if (operation >= u8(128) && operation <= u8(133)) {
        return direct_bank(b, operation - u8(128), command, out);
    } else { unit };
    let decision = two_bank_plan(a, b, command);
    if (decision@writes_a || decision@writes_b) {
        let done = staged(a, b, input, out, config, history);
        if (done@status == u8(3)) {
            return direct_query(command, pair_reject(u8(3)), out);
        } else { unit };
        done
    } else {
        direct_query(command, decision, out)
    }
}

// The checkpoint region contains two validity bytes followed by two 96-byte slots.
// Each slot stores A primary, A reverse, B primary, and B reverse in that order.
fn checkpoint_offset(slot: u8) -> usize {
    usize(2) + usize(slot) * usize(96)
}

fn checkpoint_tables_fit(a: ref<write,Index>, b: ref<write,Index>,
                         checkpoints: span<write,u8>, slot: u8) -> bool {
    slot < u8(2) && len(checkpoints) == usize(194) &&
    len(array_span(a@primary)) == usize(32) && len(array_span(a@reverse)) == usize(16) &&
    len(array_span(b@primary)) == usize(32) && len(array_span(b@reverse)) == usize(16)
}

fn save_checkpoint(a: ref<write,Index>, b: ref<write,Index>,
                   checkpoints: span<write,u8>, slot: u8) -> bool {
    if (!checkpoint_tables_fit(a, b, checkpoints, slot)) {
        return false;
    } else { unit };
    let base = checkpoint_offset(slot);
    copy_elements(subspan(checkpoints, base, usize(32)), array_span(a@primary));
    copy_elements(subspan(checkpoints, base + usize(32), usize(16)), array_span(a@reverse));
    copy_elements(subspan(checkpoints, base + usize(48), usize(32)), array_span(b@primary));
    copy_elements(subspan(checkpoints, base + usize(80), usize(16)), array_span(b@reverse));
    store(element(checkpoints, usize(slot)), u8(1));
    true
}

fn load_checkpoint(a: ref<write,Index>, b: ref<write,Index>,
                   checkpoints: span<write,u8>, slot: u8) -> bool {
    if (!checkpoint_tables_fit(a, b, checkpoints, slot)) {
        return false;
    } else { unit };
    let base = checkpoint_offset(slot);
    copy_elements(array_span(a@primary), subspan(checkpoints, base, usize(32)));
    copy_elements(array_span(a@reverse), subspan(checkpoints, base + usize(32), usize(16)));
    copy_elements(array_span(b@primary), subspan(checkpoints, base + usize(48), usize(32)));
    copy_elements(array_span(b@reverse), subspan(checkpoints, base + usize(80), usize(16)));
    true
}

fn restore_checkpoint(a: ref<write,Index>, b: ref<write,Index>,
                      history: span<write,u8>, checkpoints: span<write,u8>,
                      slot: u8) -> u8 {
    if (slot >= u8(2) || len(checkpoints) != usize(194)) {
        return u8(2);
    } else { unit };
    if (read(element(checkpoints, usize(slot))) == u8(0)) {
        return u8(4);
    } else { unit };
    match try_heap_array<u8>(usize(32)) {
        None => { u8(3) },
        Some(a_primary) => {
            match try_heap_array<u8>(usize(16)) {
                None => { release_heap(a_primary); u8(3) },
                Some(a_reverse) => {
                    match try_heap_array<u8>(usize(32)) {
                        None => {
                            release_heap(a_reverse);
                            release_heap(a_primary);
                            u8(3)
                        },
                        Some(b_primary) => {
                            match try_heap_array<u8>(usize(16)) {
                                None => {
                                    release_heap(b_primary);
                                    release_heap(a_reverse);
                                    release_heap(a_primary);
                                    u8(3)
                                },
                                Some(b_reverse) => {
                                    let work_a = Index { primary: a_primary, reverse: a_reverse };
                                    let work_b = Index { primary: b_primary, reverse: b_reverse };
                                    let prepared = loan_write(work_a) { |next_a|
                                        loan_write(work_b) { |next_b|
                                            if (load_checkpoint(next_a, next_b, checkpoints, slot)) {
                                                // No fallible work remains: record only logical A transitions.
                                                capture_pre_frame(a, history);
                                                remember_published(next_a, history);
                                                true
                                            } else { false }
                                        }
                                    };
                                    let Index { primary: next_a_primary, reverse: next_a_reverse } = work_a;
                                    let Index { primary: next_b_primary, reverse: next_b_reverse } = work_b;
                                    if (prepared) {
                                        // The synchronous batch cannot observe these replacements separately.
                                        let old_a_primary = replace(a@primary, next_a_primary);
                                        let old_a_reverse = replace(a@reverse, next_a_reverse);
                                        let old_b_primary = replace(b@primary, next_b_primary);
                                        let old_b_reverse = replace(b@reverse, next_b_reverse);
                                        release_heap(old_b_reverse);
                                        release_heap(old_b_primary);
                                        release_heap(old_a_reverse);
                                        release_heap(old_a_primary);
                                        u8(0)
                                    } else {
                                        release_heap(next_b_reverse);
                                        release_heap(next_b_primary);
                                        release_heap(next_a_reverse);
                                        release_heap(next_a_primary);
                                        u8(2)
                                    }
                                },
                            }
                        },
                    }
                },
            }
        },
    }
}

fn execute_frame(a: ref<write,Index>, b: ref<write,Index>, input: span<read,u8>,
                 out: span<write,u8>, revision: u8, history: span<write,u8>,
                 checkpoints: span<write,u8>) -> u8 {
    zero_slots(out);
    let config = header(input);
    if (!valid_header(config)) {
        publish_header(out, u8(2), u8(0), revision, u8(0));
        return revision;
    } else { unit };
    if (config@mode == u8(2) && config@expected != revision) {
        publish_header(out, u8(4), u8(0), revision, u8(0));
        return revision;
    } else { unit };
    if (config@mode == u8(6)) {
        let status = if (save_checkpoint(a, b, checkpoints, config@expected)) { u8(0) } else { u8(2) };
        publish_header(out, status, u8(0), revision, u8(0));
        return revision;
    } else { unit };
    if (config@mode == u8(7)) {
        let status = restore_checkpoint(a, b, history, checkpoints, config@expected);
        let next = if (status == u8(0)) { bump(revision) } else { revision };
        publish_header(out, status, u8(0), next, u8(0));
        return next;
    } else { unit };
    if (config@count == u8(0)) {
        publish_header(out, u8(0), u8(0), revision, u8(0));
        return revision;
    } else { unit };
    if (config@mode == u8(4) && !permitted_read(input, config@count)) {
        publish_header(out, u8(2), u8(0), revision, u8(0));
        return revision;
    } else { unit };
    let result = if (config@mode == u8(0)) {
        direct(a, b, input, out, config, history)
    } else {
        if (config@mode == u8(4)) {
            sequence(a, b, input, out, config@count, config@options == u8(1), false)
        } else {
            staged(a, b, input, out, config, history)
        }
    };
    let changed = revision_changes(config, result);
    let committed = if (config@mode != u8(3) && result@status == u8(0)) {
        result@writes
    } else { u8(0) };
    let next = if (changed) { bump(revision) } else { revision };
    publish_header(out, result@status, result@attempted, next, committed);
    next
}

fn execute(a: ref<write,Index>, b: ref<write,Index>, commands: span<read,u8>,
           results: span<write,u8>, history: span<write,u8>,
           checkpoints: span<write,u8>) -> unit {
    loop (position = usize(0), revision = u8(0)) {
        if (position > len(commands) || position > len(results)) {
            break unit;
        } else { unit };
        if (len(commands) - position < usize(16) || len(results) - position < usize(16)) {
            break unit;
        } else { unit };
        let frame = subspan(commands, position, usize(16));
        let destination = subspan(results, position, usize(16));
        let config = header(frame);
        // Mode 5 records history after its late packet; restore records it after preparation.
        if (config@mode < u8(5)) { capture_pre_frame(a, history); } else { unit };
        let next = execute_frame(a, b, frame, destination, revision, history, checkpoints);
        if (config@mode < u8(5)) { remember_published(a, history); } else { unit };
        continue(position + usize(16), next);
    }
}

export(c) fn run_index(nonnull commands: span<read,u8>, nonnull results: span<write,u8>) -> i32 {
    let n = len(commands);
    if (n > usize(1024) || n % usize(16) != usize(0) || len(results) < n) {
        return i32(2);
    } else { unit };
    if (n == usize(0)) {
        return i32(0);
    } else { unit };
    match try_heap_array<u8>(usize(32)) {
        None => { i32(3) },
        Some(a_primary) => {
            match try_heap_array<u8>(usize(16)) {
                None => { release_heap(a_primary); i32(3) },
                Some(a_reverse) => {
                    match try_heap_array<u8>(usize(32)) {
                        None => {
                            release_heap(a_reverse);
                            release_heap(a_primary);
                            i32(3)
                        },
                        Some(b_primary) => {
                            match try_heap_array<u8>(usize(16)) {
                                None => {
                                    release_heap(b_primary);
                                    release_heap(a_reverse);
                                    release_heap(a_primary);
                                    i32(3)
                                },
                                Some(b_reverse) => {
                                    let live_a = Index { primary: a_primary, reverse: a_reverse };
                                    let live_b = Index { primary: b_primary, reverse: b_reverse };
                                    let state = match try_heap_array<u8>(usize(528)) {
                                        None => { i32(3) },
                                        Some(history) => {
                                            let checkpoint_state = match try_heap_array<u8>(usize(194)) {
                                                None => { i32(3) },
                                                Some(checkpoints) => {
                                                    loan_write(history) { |journal|
                                                        loan_write(checkpoints) { |saved|
                                                            loan_write(live_a) { |a|
                                                                loan_write(live_b) { |b|
                                                                    execute(a, b, commands, results,
                                                                            array_span(journal), array_span(saved))
                                                                }
                                                            }
                                                        }
                                                    };
                                                    release_heap(checkpoints);
                                                    i32(0)
                                                },
                                            };
                                            release_heap(history);
                                            checkpoint_state
                                        },
                                    };
                                    let Index { primary: final_a_primary, reverse: final_a_reverse } = live_a;
                                    let Index { primary: final_b_primary, reverse: final_b_reverse } = live_b;
                                    release_heap(final_b_reverse);
                                    release_heap(final_b_primary);
                                    release_heap(final_a_reverse);
                                    release_heap(final_a_primary);
                                    state
                                },
                            }
                        },
                    }
                },
            }
        },
    }
}
