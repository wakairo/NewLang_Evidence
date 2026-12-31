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

fn ram_word(buf: span<write,u8>, i: usize) -> usize {
    if (i >= len(buf) || len(buf) - i < usize(2)) {
        return usize(0);
    } else { unit };
    get_ram(buf, i) + usize(256) * get_ram(buf, i + usize(1))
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

// RAM 0..109 contains logical volatile state, including the BEGIN revision.
// 128..639 is disposable image scratch; byte 110 is scratch too.
// Image fields: revision, highest ID, floor, 32 cells, receipt count,
// eight (ID, revision) receipts, then four 37-byte snapshot records.
// Bytes 219..223 hold the retirement job; 224..287 hold key revisions.
fn image_word(ram: span<write,u8>, i: usize) -> usize {
    if (i < usize(511)) { ram_word(ram, usize(128) + i) } else { usize(0) }
}

fn image_byte(ram: span<write,u8>, i: usize) -> usize {
    if (i < usize(512)) { get_ram(ram, usize(128) + i) } else { usize(0) }
}

fn image_set(ram: span<write,u8>, i: usize, value: usize) -> unit {
    if (i < usize(512)) { set_byte(ram, usize(128) + i, value) } else { unit }
}

fn image_put_word(ram: span<write,u8>, i: usize, value: usize) -> unit {
    if (i < usize(511)) { put_word(ram, usize(128) + i, value) } else { unit }
}

// Update a candidate live cell and its last-write revision together. The
// selector write later publishes both, including for a no-op value change.
fn image_write_cell(ram: span<write,u8>, key: usize, value: usize, revision: usize) -> unit {
    // Guard the complete update so invalid inputs cannot partially change it.
    if (key < usize(32) && value < usize(256) && revision <= usize(65535)) {
        image_set(ram, usize(6) + key, value);
        image_put_word(ram, usize(224) + usize(2) * key, revision);
    } else { unit }
}

fn retirement_step(ram: span<write,u8>, out: span<write,u8>, op: usize, tag: usize) -> unit {
    if (op == usize(16)) {
        if (tag <= image_word(ram, usize(4)) || tag > image_word(ram, usize(2))) {
            set_byte(out, usize(0), usize(1));
        } else {
            if (image_byte(ram, usize(219)) != usize(0)) {
                set_byte(out, usize(0), usize(4));
            } else {
                let count = image_byte(ram, usize(38));
                let target = loop (i = usize(0)) {
                    if (i >= usize(8) || i >= count) { break i; } else { unit };
                    // Receipts are sorted, so the first ID above the cut ends the captured prefix.
                    if (image_word(ram, usize(39) + usize(4) * i) > tag) {
                        break i;
                    } else { unit };
                    continue(i + usize(1));
                };
                image_set(ram, usize(219), usize(1));
                image_put_word(ram, usize(220), tag);
                image_set(ram, usize(222), usize(0));
                image_set(ram, usize(223), target);
                set_byte(ram, usize(110), usize(1));
            }
        }
    } else {
        if (image_byte(ram, usize(219)) == usize(0)) {
            set_byte(out, usize(0), usize(2));
        } else {
            if (op == usize(17)) {
                let done = image_byte(ram, usize(222));
                if (done < image_byte(ram, usize(223))) {
                    image_set(ram, usize(222), done + usize(1));
                    set_byte(ram, usize(110), usize(1));
                } else { unit }
            } else {
                if (op == usize(18)) {
                    let done = image_byte(ram, usize(222));
                    let target = image_byte(ram, usize(223));
                    let cut = image_word(ram, usize(220));
                    if (done < target) {
                        set_byte(out, usize(0), usize(4));
                    } else {
                        // Recheck current durable pins, including snapshots opened during the job.
                        let pinned = loop (i = usize(0), found = usize(0)) {
                            if (i >= usize(4)) { break found; } else { unit };
                            let p = usize(71) + usize(37) * i;
                            let captured = image_word(ram, p + usize(35));
                            let next = if (image_byte(ram, p + usize(2)) != usize(0) &&
                                           captured != usize(0) && captured <= cut) {
                                usize(1)
                            } else { found };
                            continue(i + usize(1), next);
                        };
                        if (pinned != usize(0)) {
                            set_byte(out, usize(0), usize(5));
                        } else {
                            let count = image_byte(ram, usize(38));
                            // A live job's captured prefix cannot exceed the retained receipts.
                            if (count > usize(8) || target > usize(8) || target > count) {
                                set_byte(out, usize(0), usize(1));
                                return unit;
                            } else { unit };
                            // Copy forward: later appended receipts survive the captured prefix.
                            loop (i = usize(0)) {
                                if (i >= usize(8) || i >= count - target) { break unit; } else { unit };
                                loop (j = usize(0)) {
                                    if (j >= usize(4)) { break unit; } else { unit };
                                    let v = image_byte(ram, usize(39) + usize(4) * { i + target } + j);
                                    image_set(ram, usize(39) + usize(4) * i + j, v);
                                    continue(j + usize(1));
                                };
                                continue(i + usize(1));
                            };
                            image_set(ram, usize(38), count - target);
                            image_put_word(ram, usize(4), cut);
                            image_set(ram, usize(219), usize(0));
                            set_byte(ram, usize(110), usize(1));
                        }
                    }
                } else {
                    if (op == usize(19)) {
                        image_set(ram, usize(219), usize(0));
                        set_byte(ram, usize(110), usize(1));
                    } else {
                        // JOB exposes only the durable job counters.
                        set_byte(out, usize(3), image_byte(ram, usize(222)));
                        put_word(out, usize(4), image_word(ram, usize(220)));
                        put_word(out, usize(8), image_byte(ram, usize(223)));
                    }
                }
            }
        }
    }
}

// Apply one staged mutation to a cell. EXPECT and operations outside the key's
// coverage leave it unchanged. Both transaction reads and commit validation use
// this rule so their ordered overlays cannot diverge.
fn staged_apply(op: usize, key: usize, lo: usize, hi: usize, arg: usize, value: usize) -> usize {
    // Predicates participate in conflict checks but never alter the overlay.
    if (op == usize(21)) { return value; } else { unit };
    if (op == usize(2) && key == lo) {
        arg
    } else {
        if (op == usize(3) && key >= lo && key < hi) {
            // All reachable cell values and staged arguments are bytes; guard the addition explicitly.
            if (value < usize(256) && arg < usize(256)) { { value + arg } % usize(256) } else { usize(0) }
        } else {
            if (op == usize(4) && key >= lo && key < hi) {
                usize(0)
            } else { value }
        }
    }
}

// Apply the ordered transaction log to one cell, starting from the caller's
// selected captured or live value. Zero is the sole absent representation.
fn staged_value(ram: span<write,u8>, key: usize, initial: usize) -> usize {
    // Public callers validate keys; do not apply a log to an invalid key.
    if (key >= usize(32)) { return initial; } else { unit };
    loop (i = usize(0), value = initial) {
        if (i >= usize(8) || i >= get_ram(ram, usize(3))) { break value; } else { unit };
        let p = usize(36) + usize(4) * i;
        let op = get_ram(ram, p);
        // EXPECT is checked separately during COMMIT and never changes a cell.
        // staged_apply treats it as a no-op in the transaction read overlay.
        if (op == usize(21)) {
            continue(i + usize(1), value);
        } else { unit };
        let lo = get_ram(ram, p + usize(1));
        let hi = get_ram(ram, p + usize(2));
        let arg = get_ram(ram, p + usize(3));
        let next = staged_apply(op, key, lo, hi, arg, value);
        continue(i + usize(1), next);
    }
}

// Use the same coverage rule for conflict detection and write stamping.
fn staged_covers(op: usize, key: usize, lo: usize, hi: usize) -> usize {
    // Invalid keys cannot participate in conflict detection or write stamping.
    if (key >= usize(32)) { return usize(0); } else { unit };
    if ({ op == usize(2) && key == lo } ||
        { { op == usize(3) || op == usize(4) || op == usize(21) } &&
          key >= lo && key < hi }) {
        usize(1)
    } else { usize(0) }
}

// Check each predicate at its ordered overlay position without changing the
// image. Every covered key, including an EXPECT-only key, checks its version.
// Operations are cell-local and EXPECT is a conjunction over cells, so checking
// each key's ordered overlay independently is equivalent to checking the whole
// overlay at each EXPECT. Start from current durable cells, not the BEGIN view;
// version checks reject intervening writes even when their values changed back.
fn staged_conflict(ram: span<write,u8>, key: usize, captured: usize) -> usize {
    if (key >= usize(32)) { return usize(1); } else { unit };
    let version = image_word(ram, usize(224) + usize(2) * key);
    let changed = version > captured;
    let count = get_ram(ram, usize(3));
    loop (i = usize(0), value = image_byte(ram, usize(6) + key)) {
        if (i >= usize(8) || i >= count) { break usize(0); } else { unit };
        let p = usize(36) + usize(4) * i;
        let op = get_ram(ram, p);
        let lo = get_ram(ram, p + usize(1));
        let hi = get_ram(ram, p + usize(2));
        let arg = get_ram(ram, p + usize(3));
        // EXPECT covers its interval for conflict detection but does not write it.
        let covered = staged_covers(op, key, lo, hi) != usize(0);
        // Detect intervening writes independently of the current cell value.
        if (covered && changed) {
            break usize(1);
        } else { unit };
        // Operations on other keys do not affect this key's ordered overlay.
        if (!covered) {
            continue(i + usize(1), value);
        } else { unit };
        // Evaluate EXPECT against the overlay at this position in the log.
        // A satisfied predicate leaves that overlay unchanged.
        if (op == usize(21)) {
            if (value != arg) { break usize(1); } else { unit };
            continue(i + usize(1), value);
        } else { unit };
        // The overlay remains byte-valued throughout the ordered log.
        let next = staged_apply(op, key, lo, hi, arg, value);
        continue(i + usize(1), next);
    }
}

// Check the complete transaction against one captured BEGIN revision before
// changing any candidate cells, versions, receipts, or transaction state.
// PATCH stamps its key and RESTORE stamps every key, even for unchanged bytes.
fn transaction_conflicts(ram: span<write,u8>) -> usize {
    // Maintenance writes do not change the revision saved by BEGIN.
    let captured = ram_word(ram, usize(108));
    // Revisions never decrease; a restart also discards the transaction.
    // Guard this invariant before evaluating the ordered overlay.
    if (captured > image_word(ram, usize(0))) { return usize(1); } else { unit };
    loop (i = usize(0)) {
        if (i >= usize(32)) { break usize(0); } else { unit };
        if (staged_conflict(ram, i, captured) != usize(0)) {
            break usize(1);
        } else { unit };
        continue(i + usize(1));
    }
}

fn staged_writes(ram: span<write,u8>, key: usize) -> usize {
    if (key >= usize(32)) { return usize(0); } else { unit };
    // EXPECT participates in conflict detection but never stamps a key.
    loop (i = usize(0)) {
        if (i >= usize(8) || i >= get_ram(ram, usize(3))) { break usize(0); } else { unit };
        let p = usize(36) + usize(4) * i;
        let op = get_ram(ram, p);
        // Only mutation operations stamp versions; predicates never do.
        let writes = op == usize(2) || op == usize(3) || op == usize(4);
        if (writes) {
            let lo = get_ram(ram, p + usize(1));
            let hi = get_ram(ram, p + usize(2));
            if (staged_covers(op, key, lo, hi) != usize(0)) {
                break usize(1);
            } else { unit };
        } else { unit };
        continue(i + usize(1));
    }
}

// Apply a validated transaction to the candidate image. Operations are
// cell-local, so updating one key cannot affect another key's overlay.
fn apply_transaction(ram: span<write,u8>, revision: usize) -> unit {
    // Reject an invalid revision before changing any candidate cells.
    if (revision > usize(65535)) { return unit; } else { unit };
    loop (i = usize(0)) {
        if (i >= usize(32)) { break unit; } else { unit };
        // EXPECT-only keys retain both their current value and version.
        if (staged_writes(ram, i) != usize(0)) {
            let v = staged_value(ram, i, image_byte(ram, usize(6) + i));
            image_write_cell(ram, i, v, revision);
        } else { unit };
        continue(i + usize(1));
    }
}

fn snapshot_base(slot: usize) -> usize {
    if (slot < usize(4)) { usize(71) + usize(37) * slot } else { usize(71) }
}

// A snapshot generation remains allocated after DROP and across restarts.
fn view_status(ram: span<write,u8>, view: usize, tag: usize) -> usize {
    if (view == usize(255)) {
        if (tag == usize(0)) { usize(0) } else { usize(1) }
    } else {
        if (view >= usize(4)) {
            usize(1)
        } else {
            let p = snapshot_base(view);
            if (image_byte(ram, p + usize(2)) == usize(0) ||
                image_word(ram, p) != tag) { usize(6) } else { usize(0) }
        }
    }
}

fn view_cell(ram: span<write,u8>, view: usize, key: usize) -> usize {
    // Callers validate views first; do not alias an invalid selector to slot 0.
    if (key >= usize(32) || { view >= usize(4) && view != usize(255) }) {
        return usize(0);
    } else { unit };
    if (view == usize(255)) {
        image_byte(ram, usize(6) + key)
    } else {
        image_byte(ram, snapshot_base(view) + usize(3) + key)
    }
}

fn cursor_status(ram: span<write,u8>, p: usize) -> usize {
    // Cursor records fit within RAM; also bound all subsequent offset arithmetic.
    // Restrict the record start to the volatile cursor area, not image scratch.
    if (p < usize(68) || p > usize(98)) { return usize(2); } else { unit };
    // Only the four aligned cursor records are valid record starts.
    if ({ p - usize(68) } % usize(10) != usize(0)) { return usize(2); } else { unit };
    if (get_ram(ram, p) == usize(0)) {
        usize(2)
    } else {
        let view = get_ram(ram, p + usize(1));
        if (view == usize(255)) {
            if (ram_word(ram, p + usize(4)) != image_word(ram, usize(0))) {
                usize(6)
            } else { usize(0) }
        } else {
            let s = snapshot_base(view);
            if (view >= usize(4) || image_byte(ram, s + usize(2)) == usize(0) ||
                image_word(ram, s) != ram_word(ram, p + usize(2))) {
                usize(6)
            } else { usize(0) }
        }
    }
}

export(c) fn ledger_step(nonnull cmd: span<read,u8>, nonnull disk: span<read,u8>,
                         nonnull ram: span<write,u8>, nonnull out: span<write,u8>) -> i32 {
    // A size failure must not touch either writable buffer.
    if (len(cmd) != usize(16) || len(disk) != usize(1025) ||
        len(ram) != usize(768) || len(out) != usize(1555)) {
        return i32(1);
    } else { unit };

    loop (i = usize(0)) {
        if (i >= usize(16)) { break unit; } else { unit };
        set_byte(out, i, usize(0));
        continue(i + usize(1));
    };

    let selector = get_byte(disk, usize(0));
    let active = if (selector == usize(1)) { usize(1) } else { usize(0) };
    let source = usize(1) + usize(512) * active;
    // The candidate reads only the supplied disk snapshot, never its plan.
    loop (i = usize(0)) {
        if (i >= usize(512)) { break unit; } else { unit };
        image_set(ram, i, get_byte(disk, source + i));
        continue(i + usize(1));
    };
    set_byte(ram, usize(110), usize(0));
    put_word(out, usize(6), image_word(ram, usize(0)));

    let op = get_byte(cmd, usize(0));
    let slot = get_byte(cmd, usize(1));
    let lo = get_byte(cmd, usize(2));
    let hi = get_byte(cmd, usize(3));
    let value = get_byte(cmd, usize(4));
    let direction = get_byte(cmd, usize(5));
    let tag = word(cmd, usize(6));
    let arg = word(cmd, usize(8));
    let tail_nonzero = loop (i = usize(10), found = usize(0)) {
        if (i >= usize(16)) { break found; } else { unit };
        let next = if (get_byte(cmd, i) != usize(0)) { usize(1) } else { found };
        continue(i + usize(1), next);
    };
    let uses_slot = op == usize(8) || op == usize(9) || op == usize(10) ||
                    op == usize(11) || op == usize(12) || op == usize(13) || op == usize(23);
    let uses_lo = op == usize(2) || op == usize(3) || op == usize(4) ||
                  op == usize(5) || op == usize(10) || op == usize(11) || op == usize(13) ||
                  op == usize(21) || op == usize(22);
    let uses_hi = op == usize(3) || op == usize(4) || op == usize(11) || op == usize(21);
    let uses_value = op == usize(2) || op == usize(3) || op == usize(11) ||
                     op == usize(21) || op == usize(22);
    let uses_direction = op == usize(12) || op == usize(13);
    let uses_tag = op == usize(1) || op == usize(6) || op == usize(9) ||
                   op == usize(10) || op == usize(11) || op == usize(15) || op == usize(16) ||
                   op == usize(23);
    if (op < usize(1) || op > usize(23) || arg != usize(0) || tail_nonzero != usize(0) ||
        { !uses_slot && slot != usize(0) } || { !uses_lo && lo != usize(0) } ||
        { !uses_hi && hi != usize(0) } || { !uses_value && value != usize(0) } ||
        { !uses_direction && direction != usize(0) } || { !uses_tag && tag != usize(0) } ||
        { uses_lo && lo >= usize(32) } ||
        { uses_hi && { hi > usize(32) || lo >= hi } } ||
        { uses_direction && direction > usize(1) } ||
        { { op == usize(1) || op == usize(6) || op == usize(15) } && tag == usize(0) } ||
        { { op == usize(8) || op == usize(9) || op == usize(11) ||
            op == usize(12) || op == usize(13) || op == usize(23) } && slot >= usize(4) } ||
        { op == usize(10) && slot >= usize(4) && slot != usize(255) } ||
        { op == usize(11) && value >= usize(4) && value != usize(255) } ||
        { op == usize(10) && slot == usize(255) && tag != usize(0) } ||
        { op == usize(11) && value == usize(255) && tag != usize(0) }) {
        set_byte(out, usize(0), usize(1));
        return i32(0);
    } else { unit };

    // Maintenance writes leave the transaction's captured cells and BEGIN
    // revision intact; their new versions are published with the image.
    if (op == usize(22) || op == usize(23)) {
        let status = if (op == usize(23)) { view_status(ram, slot, tag) } else { usize(0) };
        if (status != usize(0)) {
            set_byte(out, usize(0), status);
        } else {
            let revision = image_word(ram, usize(0));
            if (revision >= usize(65535)) {
                set_byte(out, usize(0), usize(3));
            } else {
                let next = revision + usize(1);
                if (op == usize(22)) {
                    image_write_cell(ram, lo, value, next);
                } else {
                    // Snapshot cells are disjoint from live cells and versions.
                    // Stamp every key, including cells whose values are unchanged.
                    loop (i = usize(0)) {
                        if (i >= usize(32)) { break unit; } else { unit };
                        let v = view_cell(ram, slot, i);
                        image_write_cell(ram, i, v, next);
                        continue(i + usize(1));
                    };
                };
                image_put_word(ram, usize(0), next);
                set_byte(ram, usize(110), usize(1));
            }
        }
    } else {
    if (op >= usize(16) && op <= usize(20)) {
        retirement_step(ram, out, op, tag);
    } else {
    if (op == usize(1)) {
        if (get_ram(ram, usize(0)) != usize(0)) {
            set_byte(out, usize(0), usize(4));
        } else {
            if (tag <= image_word(ram, usize(4))) {
                set_byte(out, usize(0), usize(7));
            } else {
                if (tag <= image_word(ram, usize(2))) {
                    set_byte(out, usize(0), usize(5));
                } else {
                    set_byte(ram, usize(0), usize(1));
                    put_word(ram, usize(1), tag);
                    set_byte(ram, usize(3), usize(0));
                    put_word(ram, usize(108), image_word(ram, usize(0)));
                    loop (i = usize(0)) {
                        if (i >= usize(32)) { break unit; } else { unit };
                        set_byte(ram, usize(4) + i, image_byte(ram, usize(6) + i));
                        continue(i + usize(1));
                    };
                }
            }
        }
    } else {
        if ({ op >= usize(2) && op <= usize(4) } || op == usize(21)) {
            if (get_ram(ram, usize(0)) == usize(0)) {
                set_byte(out, usize(0), usize(2));
            } else {
                let count = get_ram(ram, usize(3));
                if (count >= usize(8)) {
                    set_byte(out, usize(0), usize(3));
                } else {
                    let p = usize(36) + usize(4) * count;
                    set_byte(ram, p, op);
                    set_byte(ram, p + usize(1), lo);
                    set_byte(ram, p + usize(2), hi);
                    set_byte(ram, p + usize(3), value);
                    set_byte(ram, usize(3), count + usize(1));
                }
            }
        } else {
            if (op == usize(5)) {
                if (get_ram(ram, usize(0)) == usize(0)) {
                    set_byte(out, usize(0), usize(2));
                } else {
                    let v = staged_value(ram, lo, get_ram(ram, usize(4) + lo));
                    if (v == usize(0)) {
                        set_byte(out, usize(0), usize(2));
                    } else {
                        set_byte(out, usize(1), lo);
                        set_byte(out, usize(2), v);
                    }
                }
            } else {
                if (op == usize(6)) {
                    if (tag <= image_word(ram, usize(4))) {
                        set_byte(out, usize(0), usize(7));
                    } else {
                        let count = image_byte(ram, usize(38));
                        let receipt = loop (i = usize(0)) {
                            if (i >= usize(8) || i >= count) { break usize(8); } else { unit };
                            if (image_word(ram, usize(39) + usize(4) * i) == tag) {
                                break i;
                            } else { unit };
                            continue(i + usize(1));
                        };
                        if (receipt < usize(8)) {
                            // A retained receipt replays before transaction, capacity,
                            // and optimistic-conflict checks; it never ends a transaction.
                            put_word(out, usize(4), tag);
                            put_word(out, usize(8), image_word(ram, usize(41) + usize(4) * receipt));
                        } else {
                            if (get_ram(ram, usize(0)) == usize(0) ||
                                ram_word(ram, usize(1)) != tag || get_ram(ram, usize(3)) == usize(0)) {
                                set_byte(out, usize(0), usize(2));
                            } else {
                                let revision = image_word(ram, usize(0));
                                if (count >= usize(8) || revision >= usize(65535)) {
                                    set_byte(out, usize(0), usize(3));
                                } else {
                                    // Validate the overlay before changing the candidate image.
                                    // A conflict leaves the transaction and durable state intact.
                                    // All keys are checked against the same BEGIN revision.
                                    if (transaction_conflicts(ram) != usize(0)) {
                                        set_byte(out, usize(0), usize(5));
                                    } else {
                                        let next = revision + usize(1);
                                        apply_transaction(ram, next);
                                        // EXPECT-only commits still advance the live revision,
                                        // invalidating live cursors without stamping any keys.
                                        image_put_word(ram, usize(0), next);
                                        // BEGIN requires this ID to exceed the highest committed ID.
                                        // While this transaction remains active, maintenance and
                                        // retirement cannot advance that ID, and receipt replays do
                                        // not commit a new transaction. The append stays ordered.
                                        image_put_word(ram, usize(2), tag);
                                        image_put_word(ram, usize(39) + usize(4) * count, tag);
                                        image_put_word(ram, usize(41) + usize(4) * count, next);
                                        image_set(ram, usize(38), count + usize(1));
                                        put_word(out, usize(4), tag);
                                        put_word(out, usize(8), next);
                                        // Only a successful new commit ends its transaction.
                                        set_byte(ram, usize(0), usize(0));
                                        set_byte(ram, usize(110), usize(1));
                                    }
                                }
                            }
                        }
                    }
                } else {
                    if (op == usize(7)) {
                        if (get_ram(ram, usize(0)) == usize(0)) {
                            set_byte(out, usize(0), usize(2));
                        } else { set_byte(ram, usize(0), usize(0)); }
                    } else {
                        if (op == usize(8)) {
                            let p = snapshot_base(slot);
                            if (image_byte(ram, p + usize(2)) != usize(0)) {
                                set_byte(out, usize(0), usize(4));
                            } else {
                                let generation = image_word(ram, p);
                                if (generation >= usize(65535)) {
                                    set_byte(out, usize(0), usize(3));
                                } else {
                                    let next = generation + usize(1);
                                    image_put_word(ram, p, next);
                                    image_set(ram, p + usize(2), usize(1));
                                    loop (i = usize(0)) {
                                        if (i >= usize(32)) { break unit; } else { unit };
                                        image_set(ram, p + usize(3) + i, image_byte(ram, usize(6) + i));
                                        continue(i + usize(1));
                                    };
                                    image_put_word(ram, p + usize(35), image_word(ram, usize(2)));
                                    put_word(out, usize(4), next);
                                    set_byte(ram, usize(110), usize(1));
                                }
                            }
                        } else {
                            if (op == usize(9)) {
                                let p = snapshot_base(slot);
                                if (image_byte(ram, p + usize(2)) == usize(0) || image_word(ram, p) != tag) {
                                    set_byte(out, usize(0), usize(6));
                                } else {
                                    image_set(ram, p + usize(2), usize(0));
                                    set_byte(ram, usize(110), usize(1));
                                }
                            } else {
                                if (op == usize(10)) {
                                    let status = view_status(ram, slot, tag);
                                    if (status != usize(0)) {
                                        set_byte(out, usize(0), status);
                                    } else {
                                        let v = view_cell(ram, slot, lo);
                                        if (v == usize(0)) {
                                            set_byte(out, usize(0), usize(2));
                                        } else {
                                            set_byte(out, usize(1), lo);
                                            set_byte(out, usize(2), v);
                                        }
                                    }
                                } else {
                                    if (op == usize(11)) {
                                        let status = view_status(ram, value, tag);
                                        if (status != usize(0)) {
                                            set_byte(out, usize(0), status);
                                        } else {
                                            let p = usize(68) + usize(10) * slot;
                                            set_byte(ram, p, usize(1));
                                            set_byte(ram, p + usize(1), value);
                                            put_word(ram, p + usize(2), tag);
                                            put_word(ram, p + usize(4), image_word(ram, usize(0)));
                                            set_byte(ram, p + usize(6), usize(0));
                                            set_byte(ram, p + usize(7), usize(0));
                                            set_byte(ram, p + usize(8), lo);
                                            set_byte(ram, p + usize(9), hi);
                                        }
                                    } else {
                                        if (op == usize(12) || op == usize(13)) {
                                            let p = usize(68) + usize(10) * slot;
                                            let status = cursor_status(ram, p);
                                            if (status != usize(0)) {
                                                // Missing and stale cursors retain their positions.
                                                set_byte(out, usize(0), status);
                                            } else {
                                                let view = get_ram(ram, p + usize(1));
                                                let pos = get_ram(ram, p + usize(6));
                                                let previous = get_ram(ram, p + usize(7));
                                                let lower = get_ram(ram, p + usize(8));
                                                let upper = get_ram(ram, p + usize(9));
                                                let found = loop (i = usize(0)) {
                                                    if (i >= usize(32)) { break usize(32); } else { unit };
                                                    let k = if (direction == usize(0)) { i } else { usize(31) - i };
                                                    let eligible = if (op == usize(13)) {
                                                        if (direction == usize(0)) { k >= lo } else { k <= lo }
                                                    } else {
                                                        if (direction == usize(0)) {
                                                            pos == usize(0) || pos == usize(1) ||
                                                            { pos == usize(2) && k > previous }
                                                        } else {
                                                            pos == usize(0) || pos == usize(3) ||
                                                            { pos == usize(2) && k < previous }
                                                        }
                                                    };
                                                    if (k >= lower && k < upper && eligible && view_cell(ram, view, k) != usize(0)) {
                                                        break k;
                                                    } else { unit };
                                                    continue(i + usize(1));
                                                };
                                                if (found == usize(32)) {
                                                    set_byte(out, usize(0), usize(2));
                                                    let boundary = if (direction == usize(0)) { usize(3) } else { usize(1) };
                                                    set_byte(ram, p + usize(6), boundary);
                                                } else {
                                                    set_byte(ram, p + usize(6), usize(2));
                                                    set_byte(ram, p + usize(7), found);
                                                    set_byte(out, usize(1), found);
                                                    set_byte(out, usize(2), view_cell(ram, view, found));
                                                }
                                            }
                                        } else {
                                            if (op == usize(14)) {
                                                set_byte(out, usize(3), image_byte(ram, usize(38)));
                                                put_word(out, usize(4), image_word(ram, usize(2)));
                                                put_word(out, usize(8), image_word(ram, usize(4)));
                                            } else {
                                                // RECEIPT checks the floor before looking for a receipt.
                                                if (tag <= image_word(ram, usize(4))) {
                                                    set_byte(out, usize(0), usize(7));
                                                } else {
                                                    let count = image_byte(ram, usize(38));
                                                    let receipt = loop (i = usize(0)) {
                                                        if (i >= usize(8) || i >= count) { break usize(8); } else { unit };
                                                        if (image_word(ram, usize(39) + usize(4) * i) == tag) {
                                                            break i;
                                                        } else { unit };
                                                        continue(i + usize(1));
                                                    };
                                                    if (receipt >= usize(8)) {
                                                        set_byte(out, usize(0), usize(2));
                                                    } else {
                                                        put_word(out, usize(4), tag);
                                                        put_word(out, usize(8), image_word(ram, usize(41) + usize(4) * receipt));
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    };
    };
    };

    put_word(out, usize(6), image_word(ram, usize(0)));
    if (get_ram(ram, usize(110)) != usize(0)) {
        let inactive = usize(1) - active;
        let destination = usize(1) + usize(512) * inactive;
        // Prepare the entire inactive image using distinct offsets. Every attempt
        // overwrites all 512 bytes, including after a failed partial preparation;
        // successive failed attempts therefore cannot leave stale candidate bytes
        // in a published image. The active image remains untouched. The final
        // selector entry is the sole durable publication point, even when cell
        // values are unchanged; a cut after it exposes the complete new image.
        loop (i = usize(0)) {
            if (i >= usize(512)) { break unit; } else { unit };
            write_entry(out, i, destination + i, image_byte(ram, i));
            continue(i + usize(1));
        };
        write_entry(out, usize(512), usize(0), inactive);
        put_word(out, usize(10), usize(513));
    } else { unit };
    i32(0)
}
