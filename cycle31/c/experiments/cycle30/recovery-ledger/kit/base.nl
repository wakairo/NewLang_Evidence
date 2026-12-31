// Parentheses after `if` delimit its condition. Use braces to group a subexpression.
// Guard each byte access against its span length and keep mutable subspans disjoint.
fn get_byte(buf: span<read,u8>, i: usize) -> usize {
    if (i < len(buf)) { usize(read(element(buf, i))) } else { usize(0) }
}

fn get_ram(buf: span<write,u8>, i: usize) -> usize {
    if (i < len(buf)) { usize(read(element(buf, i))) } else { usize(0) }
}

fn set_byte(buf: span<write,u8>, i: usize, value: usize) -> unit {
    if (i < len(buf) && value < usize(256)) {
        store(element(buf, i), u8(value))
    } else { unit }
}

fn word(buf: span<read,u8>, i: usize) -> usize {
    if (i >= len(buf) || len(buf) - i < usize(2)) {
        return usize(0);
    } else { unit };
    get_byte(buf, i) + usize(256) * get_byte(buf, i + usize(1))
}

fn put_word(buf: span<write,u8>, i: usize, value: usize) -> unit {
    if (i < len(buf) && len(buf) - i >= usize(2)) {
        set_byte(buf, i, value % usize(256));
        set_byte(buf, i + usize(1), value / usize(256))
    } else { unit }
}

fn write_entry(out: span<write,u8>, index: usize, offset: usize, value: usize) -> unit {
    if (index < usize(513)) {
        let p = usize(16) + usize(3) * index;
        put_word(out, p, offset);
        set_byte(out, p + usize(2), value)
    } else { unit }
}

export(c) fn ledger_step(nonnull cmd: span<read,u8>, nonnull disk: span<read,u8>,
                         nonnull ram: span<write,u8>, nonnull out: span<write,u8>) -> i32 {
    if (len(cmd) != usize(16) || len(disk) != usize(1025) ||
        len(ram) != usize(768) || len(out) != usize(1555)) {
        return i32(1);
    } else { unit };
    loop (i = usize(0)) {
        if (i >= usize(16)) { break unit; } else { unit };
        set_byte(out, i, usize(0));
        continue(i + usize(1));
    };
    set_byte(out, usize(0), usize(1));
    i32(0)
}
