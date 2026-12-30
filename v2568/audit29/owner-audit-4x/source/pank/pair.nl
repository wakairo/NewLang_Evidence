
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
