"""Build known-working reference material; it is excluded from all model prompts."""
import argparse
from pathlib import Path

from guard_oracle import BASE_PATH

C_CONDITIONS = (
    "writes == WRITE_BOTH",
    "lookup_key(&before->banks[BANK_B], key).status == MISSING",
    "anchor.status == OK && target.status == OK && anchor.record.value == target.record.value",
    "after_a.status == OK && anchor.record.value == after_a.record.value && anchor.record.tag == after_a.record.tag",
    "anchor.record.tag == target.record.tag",
)
PANK_CONDITIONS = (
    "done@write_a && done@write_b",
    "old_b@status == u8(1)",
    "anchor@status == u8(0) && target@status == u8(0) && anchor@value == target@value",
    "after_a@status == u8(0) && target@status == u8(0) && anchor@value == after_a@value && anchor@tag == after_a@tag",
    "anchor@tag == target@tag",
)
BASENAMES = {"c":"index.c", "pank":"index.nl"}


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected exactly one frozen anchor {old!r}")
    return text.replace(old, new, 1)


def c_source(text, level):
    text = once(text, "    PREVIEW,\n    READ\n", "    PREVIEW,\n    READ,\n    GUARDED\n")
    text = once(text, "frame->mode > READ", "frame->mode > GUARDED")
    text = once(text, "    if (frame->mode == DIRECT && frame->count != 1)",
                "    if (frame->mode == GUARDED && frame->expected_revision >= SLOTS)\n"
                "        return INVALID;\n"
                "    if (frame->mode == DIRECT && frame->count != 1)")
    params = ["enum WriteMask writes"]
    variables = []
    if level >= 2:
        params += ["const struct Owners *before", "uint8_t key"]
    if level >= 3:
        params += ["const struct Owners *after"]
        variables += ["    const struct Reply anchor = lookup_key(&before->banks[BANK_A], key);",
                      "    const struct Reply target = lookup_key(&after->banks[BANK_B], key);"]
    if level >= 4:
        variables.append("    const struct Reply after_a = lookup_key(&after->banks[BANK_A], key);")
    signature = "static bool guard_passes(" + ",\n                         ".join(params) + ")\n{\n"
    body = ("\n".join(variables) + "\n" if variables else "")
    body += "    return " + "\n        && ".join(C_CONDITIONS[:level]) + ";\n}\n\n"
    text = once(text, "static void dispatch_transaction(", signature + body + "static void dispatch_transaction(")
    args = ["execution.writes"]
    if level >= 2:
        args.extend(["&index->live", "frame->expected_revision"])
    if level >= 3:
        args.append("&prepared")
    text = once(text, "    finish_owners(&index->live, &prepared, execution.writes);",
                "    if (frame->mode == GUARDED && !guard_passes(" + ", ".join(args) + ")) {\n"
                "        reply->status = CONFLICT;\n        release_owners(&prepared);\n        return;\n    }\n\n"
                "    finish_owners(&index->live, &prepared, execution.writes);")
    return once(text, "    case PREVIEW:\n        dispatch_transaction(", "    case PREVIEW:\n    case GUARDED:\n        dispatch_transaction(")


def pank_source(text, level):
    text = once(text, "config@mode > u8(4)", "config@mode > u8(5)")
    text = once(text, "    config@mode != u8(0) || config@count == u8(1)",
                "    if (config@mode == u8(5) && config@expected >= u8(16)) {\n"
                "        return false;\n    } else { unit };\n"
                "    config@mode != u8(0) || config@count == u8(1)")
    params = ["done: Progress", "config: Header"]
    variables = []
    if level >= 2:
        params += ["b: ref<write,Index>"]
        variables += ["    let old_b = key_reply(b, config@expected);"]
    if level >= 3:
        params += ["a: ref<write,Index>", "b_scratch: ref<write,Index>"]
        variables += ["    let anchor = key_reply(a, config@expected);",
                      "    let target = key_reply(b_scratch, config@expected);"]
    if level >= 4:
        params += ["a_scratch: ref<write,Index>"]
        variables += ["    let after_a = key_reply(a_scratch, config@expected);"]
    predicate = (f"fn checked_guard({', '.join(params)}) -> Progress {{\n"
                 "    if (config@mode != u8(5) || done@status != u8(0)) {\n"
                 "        return done;\n    } else { unit };\n")
    if variables:
        predicate += "\n".join(variables) + "\n"
    predicate += ("    if (" + "\n        && ".join(PANK_CONDITIONS[:level]) + ") {\n        done\n"
                  "    } else {\n"
                  "        Progress {\n            status: u8(4),\n            attempted: done@attempted,\n"
                  "            writes: u8(0),\n            write_a: false,\n            write_b: false,\n        }\n"
                  "    }\n}\n\n")
    text = once(text, "fn staged(", predicate + "fn staged(")
    args = ["done", "config"]
    if level >= 2:
        args.append("b")
    if level >= 3:
        args += ["a", "b_scratch"]
    if level >= 4:
        args.append("a_scratch")
    return once(text, "                                                sequence(a_scratch, b_scratch, input, out,\n"
                "                                                         config@count, config@options == u8(1), true)",
                "                                                let done = sequence(a_scratch, b_scratch, input, out,\n"
                "                                                                    config@count, config@options == u8(1), true);\n"
                f"                                                checked_guard({', '.join(args)})")


def baseline(language):
    return (BASE_PATH/"variants/02"/BASENAMES[language]).read_text()


def reference(language, level):
    transform = c_source if language == "c" else pank_source
    return transform(baseline(language), level)


def missing_final_release(language, level):
    source = reference(language, level)
    if language == "c":
        return once(source, "    release_owners(&index.live);",
                    "    release_bank(&index.live.banks[BANK_A]);\n"
                    "    free(index.live.banks[BANK_B].reverse);")
    return once(source, "                                    release_heap(final_b_primary);\n", "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("level", type=int, choices=range(1, 6))
    parser.add_argument("language", choices=BASENAMES)
    parser.add_argument("--missing-final-release", action="store_true")
    args = parser.parse_args()
    material = missing_final_release if args.missing_final_release else reference
    args.output.write_text(material(args.language, args.level))
