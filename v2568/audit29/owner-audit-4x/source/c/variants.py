"""Generate the predecessor and three local mutations from the fixed C17 reference."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected exactly one source location for {old!r}")
    return source.replace(old, new, 1)


FINISH = "    finish_owners(&index->live, &prepared, execution.writes);"
ROLLBACK = """    if (reply->status != OK || frame->mode == PREVIEW) {
        release_owners(&prepared);
        return;
    }"""
PLANNING = """    struct Dispatch result = {0};
    for (size_t slot = 0; slot < frame->count; ++slot) {"""
FAILURE_BRANCH = """        if (plan.reply.status != OK) {
            if (tolerated_missing(frame, plan.reply, type))
                continue;

            reply->status = plan.reply.status;
            return result;
        }"""


def baseline(source):
    return replace_once(source, FINISH, """    for (enum BankId bank = BANK_A; bank < BANK_COUNT; ++bank) {
        if (bank_is_selected(execution.writes, bank))
            copy_bank(&index->live.banks[bank], &prepared.banks[bank]);
    }
    release_owners(&prepared);""")


def candidate_one(source):
    source = replace_once(source, "    uint8_t writes_count;\n};",
                          "    uint8_t writes_count;\n    bool recorded_b;\n};")
    source = replace_once(source, PLANNING, PLANNING.replace(
        "    for (", "    bool missing_query_seen = false;\n    for (", 1))
    source = replace_once(source, FAILURE_BRANCH, """        if (plan.reply.status != OK) {
            if (tolerated_missing(frame, plan.reply, type)) {
                missing_query_seen = true;
                continue;
            }

            const bool failed_mutation = type.kind == LOCAL_MUTATION
                || type.kind == CROSS_MUTATION;
            result.recorded_b = missing_query_seen && failed_mutation
                && bank_is_selected(result.writes, BANK_B);
            reply->status = plan.reply.status;
            return result;
        }""")
    return replace_once(source, ROLLBACK, """    if (reply->status != OK || frame->mode == PREVIEW) {
        if (frame->mode == ATOMIC && execution.recorded_b)
            finish_owners(&index->live, &prepared, WRITE_B);
        else
            release_owners(&prepared);
        return;
    }""")


def candidate_three(source):
    source = replace_once(source, "    uint8_t writes_count;\n};",
                          "    uint8_t writes_count;\n    bool b_observed_after_copy;\n};")
    source = replace_once(source, "    size_t change_count;\n    enum WriteMask writes;\n};",
                          "    size_t change_count;\n    enum WriteMask writes;\n    enum BankId observed_bank;\n};")
    source = replace_once(source, """        : lookup_tag(index, number);
    return no_changes(reply);""", """        : lookup_tag(index, number);
    struct CommandPlan plan = no_changes(reply);
    plan.observed_bank = bank;
    return plan;""")
    source = replace_once(source, PLANNING, PLANNING.replace(
        "    for (", "    bool copied_to_b = false;\n    for (", 1))
    source = replace_once(source, """        if (plan.writes != WRITE_NONE) {
            apply_plan(prepared, &plan);""", """        const bool local_lookup_in_b = type.kind == LOCAL_QUERY && type.bank == BANK_B;
        const bool selected_b = type.kind == CROSS_QUERY && plan.observed_bank == BANK_B;
        if (copied_to_b && (local_lookup_in_b || selected_b))
            result.b_observed_after_copy = true;
        if (type.kind == CROSS_MUTATION && type.operation == COPY_A_TO_B)
            copied_to_b = true;

        if (plan.writes != WRITE_NONE) {
            apply_plan(prepared, &plan);""")
    return replace_once(source, FINISH, """    if (frame->mode == ATOMIC && execution.b_observed_after_copy) {
        copy_bank(&index->live.banks[BANK_B], &prepared.banks[BANK_B]);
        finish_owners(&index->live, &prepared, execution.writes & WRITE_A);
    } else {
        finish_owners(&index->live, &prepared, execution.writes);
    }""")


def candidate_four(source):
    return replace_once(source, ROLLBACK, """    if (reply->status != OK || frame->mode == PREVIEW) {
        release_owners(&prepared);
        if (reply->status == OK && execution.writes == WRITE_BOTH) {
            index->revision = (uint8_t)(index->revision + 1U);
            reply->revision = index->revision;
        }
        return;
    }""")


def write_source(path, source):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source)


def main():
    normal = (ROOT / "index.c").read_text()
    write_source(ROOT / "baseline/index.c", baseline(normal))
    variants = {1: candidate_one(normal), 2: normal,
                3: candidate_three(normal), 4: candidate_four(normal)}
    for number, source in variants.items():
        write_source(ROOT / f"variants/{number:02}/index.c", source)


if __name__ == "__main__":
    main()
