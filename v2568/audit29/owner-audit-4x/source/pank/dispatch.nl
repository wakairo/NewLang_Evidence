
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

fn staged(a: ref<write,Index>, b: ref<write,Index>, input: span<read,u8>,
          out: span<write,u8>, config: Header) -> Progress {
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
                                                sequence(a_scratch, b_scratch, input, out,
                                                         config@count, config@options == u8(1), true)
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
          out: span<write,u8>, config: Header) -> Progress {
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
        let done = staged(a, b, input, out, config);
        if (done@status == u8(3)) {
            return direct_query(command, pair_reject(u8(3)), out);
        } else { unit };
        done
    } else {
        direct_query(command, decision, out)
    }
}

fn execute_frame(a: ref<write,Index>, b: ref<write,Index>, input: span<read,u8>,
                 out: span<write,u8>, revision: u8) -> u8 {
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
    if (config@count == u8(0)) {
        publish_header(out, u8(0), u8(0), revision, u8(0));
        return revision;
    } else { unit };
    if (config@mode == u8(4) && !permitted_read(input, config@count)) {
        publish_header(out, u8(2), u8(0), revision, u8(0));
        return revision;
    } else { unit };
    let result = if (config@mode == u8(0)) {
        direct(a, b, input, out, config)
    } else {
        if (config@mode == u8(4)) {
            sequence(a, b, input, out, config@count, config@options == u8(1), false)
        } else {
            staged(a, b, input, out, config)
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
           results: span<write,u8>) -> unit {
    loop (position = usize(0), revision = u8(0)) {
        if (position > len(commands) || position > len(results)) {
            break unit;
        } else { unit };
        if (len(commands) - position < usize(16) || len(results) - position < usize(16)) {
            break unit;
        } else { unit };
        let frame = subspan(commands, position, usize(16));
        let destination = subspan(results, position, usize(16));
        let next = execute_frame(a, b, frame, destination, revision);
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
                                    loan_write(live_a) { |a|
                                        loan_write(live_b) { |b|
                                            execute(a, b, commands, results)
                                        }
                                    };
                                    let Index { primary: final_a_primary, reverse: final_a_reverse } = live_a;
                                    let Index { primary: final_b_primary, reverse: final_b_reverse } = live_b;
                                    release_heap(final_b_reverse);
                                    release_heap(final_b_primary);
                                    release_heap(final_a_reverse);
                                    release_heap(final_a_primary);
                                    i32(0)
                                },
                            }
                        },
                    }
                },
            }
        },
    }
}
