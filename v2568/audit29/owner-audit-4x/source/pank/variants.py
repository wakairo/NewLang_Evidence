"""Produce the earlier owner-adoption policy and the three calibrated defects."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent

COPY_BACK = """
                                    if (adopt_{bank} && back_{bank}) {{
                                        loan_write(work_{bank}) {{ |scratch|
                                            let copied = copy_bank({bank}, scratch);
                                            unit
                                        }};
                                    }} else {{ unit }};
""".lstrip("\n")
AFTER_LOCALS = "                                    let Index { primary: next_a_primary, reverse: next_a_reverse } = work_a;"
RECORD_WRITES = "        write_b: prior@write_b || { success && plan@writes_b },"
COMMIT_B = "    config@mode != u8(3) && result@status == u8(0) && result@write_b"


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"expected one source location for {old!r}")
    return text.replace(old, new, 1)


def add_progress(text, fields):
    decl = "    write_b: bool,\n}\n"
    text = once(text, decl, decl[:-2] + "".join(f"    {field}: bool,\n" for field in fields) + "}\n")
    initial = "        write_b: false,\n    }"
    if text.count(initial) != 2:
        raise ValueError("both initial Progress values must be present")
    inserted = initial[:-5] + "".join(f"        {field}: false,\n" for field in fields) + "    }"
    return text.replace(initial, inserted)


def copy_old_owners(text, flags):
    conditions = ""
    for bank, predicate in flags.items():
        conditions += f"                                    let back_{bank} = {predicate};\n"
        conditions += COPY_BACK.format(bank=bank)
        start = f"                                    if (adopt_{bank}) {{"
        text = once(text, start, start.replace(")", f" && !back_{bank})", 1))
    return once(text, AFTER_LOCALS, conditions + AFTER_LOCALS)


def earlier(text):
    preceding_mode = "config@mode == u8(1) || config@mode == u8(2)"
    return copy_old_owners(text, {"a": preceding_mode, "b": preceding_mode})


def first(text):
    text = add_progress(text, ("tolerated_missing", "failed_mutation"))
    text = once(text, RECORD_WRITES, RECORD_WRITES + """
        tolerated_missing: prior@tolerated_missing || allowed,
        failed_mutation: status != u8(0) && is_mutator(command@operation),""")
    extra = """fn is_mutator(operation: u8) -> bool {
    operation == u8(0) || operation == u8(1) ||
    operation == u8(4) || operation == u8(5) ||
    operation == u8(128) || operation == u8(129) ||
    operation == u8(132) || operation == u8(133) ||
    operation == u8(6) || operation == u8(7) ||
    { operation >= u8(10) && operation <= u8(13) }
}

"""
    text = once(text, "fn after_command(", extra + "fn after_command(")
    return once(text, COMMIT_B, """
    if (config@mode == u8(1) && result@tolerated_missing && result@failed_mutation) {
        return result@write_b;
    } else { unit };
"""[1:] + COMMIT_B)


def third(text):
    text = add_progress(text, ("copied_to_b", "queried_after_copy"))
    text = once(text, "    let success = reply@status == u8(0);", """    let success = reply@status == u8(0);
    let observed_b = prior@copied_to_b && success &&
                     is_query(command@operation) && plan@selected_b;""")
    text = once(text, RECORD_WRITES, RECORD_WRITES + """
        copied_to_b: prior@copied_to_b || { success && command@operation == u8(10) },
        queried_after_copy: prior@queried_after_copy || observed_b,""")
    return copy_old_owners(text, {"b": "config@mode == u8(1) && result@queried_after_copy"})


def fourth(text):
    original = "    config@mode != u8(3) && result@status == u8(0) && result@writes != u8(0)"
    return once(text, original, """    if (config@mode == u8(3) && result@status == u8(0) && result@write_a && result@write_b) {
        return true;
    } else { unit };
""" + original)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


if __name__ == "__main__":
    normal = (ROOT / "variants/02/index.nl").read_text()
    write(ROOT / "baseline/index.nl", earlier(normal))
    for code, operation in (("01", first), ("03", third), ("04", fourth)):
        write(ROOT / "variants" / code / "index.nl", operation(normal))
