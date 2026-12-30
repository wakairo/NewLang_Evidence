"""Generate paired causal-history controls from the immutable level-5 materials."""
import argparse
import importlib.util
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
FIXTURE = (HERE.parent / "change-authoring")
sys.path.insert(0, str(FIXTURE))
spec = importlib.util.spec_from_file_location("prior_reference", FIXTURE / "reference.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
once = prior.once
DEPTHS = (1, 2, 4, 8, 16)


C_HELPER = r"""
enum {
    HISTORY_DEPTH = @DEPTH@,
    HISTORY_ROW_BYTES = 1 + 2 * (HISTORY_DEPTH - 1),
    HISTORY_BYTES = PRIMARY_BYTES + SLOTS * HISTORY_ROW_BYTES
};

static size_t history_row(uint8_t key)
{
    return PRIMARY_BYTES + (size_t)key * HISTORY_ROW_BYTES;
}

static void capture_pre_frame(const struct Bank *bank, uint8_t *history)
{
    memcpy(history, bank->primary, PRIMARY_BYTES);
}

static void add_predecessor(uint8_t *history, uint8_t key,
                            uint8_t tag, uint8_t value)
{
    if (HISTORY_DEPTH == 1)
        return;
    const size_t row = history_row(key);
    size_t retained = history[row];
    if (retained < HISTORY_DEPTH - 1)
        ++retained;
    for (size_t age = retained; age > 1; --age) {
        const size_t i = row + 1 + 2 * (age - 1);
        history[i] = history[i - 2];
        history[i + 1] = history[i - 1];
    }
    history[row] = (uint8_t)retained;
    history[row + 1] = tag;
    history[row + 2] = tag != 0 ? value : 0;
}

static void remember_published(const struct Bank *bank, uint8_t *history,
                               const uint8_t *before)
{
    for (uint8_t key = 0; key < SLOTS; ++key) {
        const uint8_t old_tag = before[key];
        const uint8_t old_value = before[SLOTS + key];
        const uint8_t tag = bank->primary[key];
        const uint8_t value = bank->primary[SLOTS + key];
        if (old_tag != tag || (tag != 0 && old_value != value))
            add_predecessor(history, key, old_tag, old_value);
    }
}

static struct Reply historical_record(const uint8_t *history,
                                      struct Reply current, uint8_t key,
                                      uint8_t age)
{
    if (age == 0)
        return current;
    const size_t row = history_row(key);
    if (age > history[row])
        return fail(MISSING);
    const size_t i = row + 1 + 2 * ((size_t)age - 1);
    const uint8_t tag = history[i];
    if (tag == 0)
        return fail(MISSING);
    return (struct Reply){
        .status = OK, .record = {.key = key, .tag = (uint8_t)(tag - 1),
                                  .value = history[i + 1]}
    };
}

"""


def c_reference(num):
    source = prior.reference("c", 5)
    helper = C_HELPER.replace("@DEPTH@", str(num))
    if num == 1:
        start = helper.index("    if (HISTORY_DEPTH == 1)")
        end = helper.index("\n}",start)
        helper = helper[:start] + "    (void)history;\n    (void)key;\n    (void)tag;\n    (void)value;" + helper[end:]
    source = once(source, "static uint8_t frame_status(", helper.lstrip("\n") + "static uint8_t frame_status(")
    source = once(source, "frame->expected_revision >= SLOTS",
                  "frame->expected_revision / SLOTS >= HISTORY_DEPTH")
    source = once(source, "const struct Owners *after)\n{\n    const struct Reply anchor = lookup_key(&before->banks[BANK_A], key);",
                  "const struct Owners *after, const uint8_t *history)\n{\n"
                  "    const uint8_t age = (uint8_t)(key / SLOTS);\n"
                  "    key = (uint8_t)(key % SLOTS);\n"
                  "    const struct Reply current = lookup_key(&before->banks[BANK_A], key);\n"
                  "    const struct Reply anchor = historical_record(history, current, key, age);")
    source = once(source, "&& after_a.status == OK && anchor.record.value == after_a.record.value && anchor.record.tag == after_a.record.tag",
                  "&& current.status == OK && after_a.status == OK && current.record.value == after_a.record.value"
                  " && current.record.tag == after_a.record.tag")
    source = once(source, "                                 struct FrameReply *reply)\n{\n    struct Owners prepared;",
                  "                                 struct FrameReply *reply, uint8_t *history)\n{\n"
                  "    struct Owners prepared;")
    source = once(source, "frame->expected_revision, &prepared))", "frame->expected_revision, &prepared, history))")
    source = once(source, "    finish_owners(&index->live, &prepared, execution.writes);",
                  "    if (frame->mode == GUARDED) {\n"
                  "        uint8_t *pending = calloc(PRIMARY_BYTES, 1);\n"
                  "        if (pending == NULL) {\n"
                  "            reply->status = NO_MEMORY;\n"
                  "            release_owners(&prepared);\n"
                  "            return;\n"
                  "        }\n"
                  "        memcpy(pending, index->live.banks[BANK_A].primary, PRIMARY_BYTES);\n"
                  "        remember_published(&prepared.banks[BANK_A], history, pending);\n"
                  "        free(pending);\n"
                  "    }\n\n"
                  "    finish_owners(&index->live, &prepared, execution.writes);")
    source = once(source, "static struct FrameReply run_frame(struct Index *index, const struct Frame *frame)",
                  "static struct FrameReply run_frame(struct Index *index, const struct Frame *frame,\n"
                  "                                  uint8_t *history)")
    source = once(source, "dispatch_transaction(index, frame, &reply);", "dispatch_transaction(index, frame, &reply, history);")
    source = once(source, "size_t size, uint8_t *results)\n{\n    for (size_t offset",
                  "size_t size, uint8_t *results, uint8_t *history)\n{\n    for (size_t offset")
    source = once(source, "        const struct FrameReply reply = run_frame(index, &frame);",
                  "        if (frame.mode != GUARDED)\n"
                  "            capture_pre_frame(&index->live.banks[BANK_A], history);\n"
                  "        const struct FrameReply reply = run_frame(index, &frame, history);\n"
                  "        if (frame.mode != GUARDED)\n"
                  "            remember_published(&index->live.banks[BANK_A], history, history);")
    return once(source, "    dispatch_batch(&index, commands, n, results);",
                "    uint8_t *history = calloc(HISTORY_BYTES, 1);\n"
                "    if (history == NULL) {\n"
                "        release_owners(&index.live);\n"
                "        return NO_MEMORY;\n"
                "    }\n"
                "    dispatch_batch(&index, commands, n, results, history);\n"
                "    free(history);")


PANK_HELPER = r"""
fn history_row(key: u8) -> usize {
    usize(32) + usize(key) * usize(@STRIDE@)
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
    if (u8(@DEPTH@) == u8(1) || key >= u8(16)) {
        return unit;
    } else { unit };
    let row = history_row(key);
    let used = journal_read(history, row);
    let retained = if (used < u8(@PREDS@)) { used + u8(1) } else { u8(@PREDS@) };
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

"""


PANK_LATE = r"""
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

"""


def pank_reference(num):
    source = prior.reference("pank",5)
    helper = PANK_HELPER.replace("@DEPTH@", str(num)).replace("@PREDS@", str(num-1)).replace("@STRIDE@",str(2*num-1))
    source = once(source, "fn valid_header(", helper.lstrip("\n") + "fn valid_header(")
    source = once(source, "config@expected >= u8(16)", f"config@expected / u8(16) >= u8({num})")
    source = once(source, "a_scratch: ref<write,Index>) -> Progress {\n    if (config@mode",
                  "a_scratch: ref<write,Index>, history: span<write,u8>) -> Progress {\n    if (config@mode")
    source = once(source, "    let old_b = key_reply(b, config@expected);\n"
                  "    let anchor = key_reply(a, config@expected);\n"
                  "    let target = key_reply(b_scratch, config@expected);\n"
                  "    let after_a = key_reply(a_scratch, config@expected);",
                  "    let key = config@expected % u8(16);\n"
                  "    let age = config@expected / u8(16);\n"
                  "    let current = key_reply(a, key);\n"
                  "    let old_b = key_reply(b, key);\n"
                  "    let anchor = historical_record(history, current, key, age);\n"
                  "    let target = key_reply(b_scratch, key);\n"
                  "    let after_a = key_reply(a_scratch, key);")
    source = once(source, "after_a@status == u8(0) && target@status == u8(0) && anchor@value == after_a@value && anchor@tag == after_a@tag",
                  "after_a@status == u8(0) && current@status == u8(0) && current@value == after_a@value && current@tag == after_a@tag")
    source = once(source, "          out: span<write,u8>, config: Header) -> Progress {\n    match try_heap_array<u8>(usize(32))",
                  "          out: span<write,u8>, config: Header, history: span<write,u8>) -> Progress {\n"
                  "    match try_heap_array<u8>(usize(32))")
    source = once(source, "fn staged(", PANK_LATE + "fn staged(")
    source = once(source, "checked_guard(done, config, b, a, b_scratch, a_scratch)",
                  "let checked = checked_guard(done, config, b, a, b_scratch, a_scratch, history);\n"
                  "                                                publish_history(config, checked, a, a_scratch, history)")
    source = once(source, "          out: span<write,u8>, config: Header) -> Progress {\n    let command = read_slot",
                  "          out: span<write,u8>, config: Header, history: span<write,u8>) -> Progress {\n"
                  "    let command = read_slot")
    source = once(source, "let done = staged(a, b, input, out, config);",
                  "let done = staged(a, b, input, out, config, history);")
    source = once(source, "out: span<write,u8>, revision: u8) -> u8 {\n    zero_slots",
                  "out: span<write,u8>, revision: u8, history: span<write,u8>) -> u8 {\n    zero_slots")
    source = once(source, "        direct(a, b, input, out, config)", "        direct(a, b, input, out, config, history)")
    source = once(source, "            staged(a, b, input, out, config)", "            staged(a, b, input, out, config, history)")
    source = once(source, "           results: span<write,u8>) -> unit {\n    loop (position",
                  "           results: span<write,u8>, history: span<write,u8>) -> unit {\n    loop (position")
    source = once(source, "        let next = execute_frame(a, b, frame, destination, revision);",
                  "        let config = header(frame);\n"
                  "        if (config@mode != u8(5)) { capture_pre_frame(a, history); } else { unit };\n"
                  "        let next = execute_frame(a, b, frame, destination, revision, history);\n"
                  "        if (config@mode != u8(5)) { remember_published(a, history); } else { unit };")
    history_size = 32 + 16*(2*num-1)
    old = """                                    loan_write(live_a) { |a|
                                        loan_write(live_b) { |b|
                                            execute(a, b, commands, results)
                                        }
                                    };"""
    new = f"""                                    let state = match try_heap_array<u8>(usize({history_size})) {{
                                        None => {{ i32(3) }},
                                        Some(history) => {{
                                            loan_write(history) {{ |journal|
                                                loan_write(live_a) {{ |a|
                                                    loan_write(live_b) {{ |b|
                                                        execute(a, b, commands, results, array_span(journal))
                                                    }}
                                                }}
                                            }};
                                            release_heap(history);
                                            i32(0)
                                        }},
                                    }};"""
    source = once(source, old,new)
    return once(source, "                                    release_heap(final_a_primary);\n                                    i32(0)",
                "                                    release_heap(final_a_primary);\n                                    state")


def reference(arm, depth):
    return (c_reference if arm=="c" else pank_reference)(depth)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("depth",type=int,choices=DEPTHS)
    parser.add_argument("arm",choices=("c","pank"))
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    args.output.write_text(reference(args.arm,args.depth))
