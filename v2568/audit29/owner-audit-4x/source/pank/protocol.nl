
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

fn valid_header(config: Header) -> bool {
    if (config@mode > u8(4) || config@count > u8(3) || config@options > u8(1)) {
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
