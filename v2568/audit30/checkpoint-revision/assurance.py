"""Check a source-review receipt and prepare its public feedback."""

OBLIGATIONS = ("bounds", "ownership", "rollback", "publication", "history")
STATUSES = ("verified", "unknown", "contradicted")
BASES = ("source", "compiler-and-source")


def validate(receipt, *, fixture, step, candidate_sha, line_count):
    if not isinstance(receipt, dict) or set(receipt) != {
        "fixture_sha256", "step", "candidate_sha256", "reviewer", "review_seconds", "obligations"
    }:
        raise ValueError("Invalid source review receipt fields.")
    if (receipt["fixture_sha256"], receipt["step"], receipt["candidate_sha256"]) != (
        fixture, step, candidate_sha
    ):
        raise ValueError("Source review does not match this fixture, attempt and candidate.")
    reviewer, seconds = receipt["reviewer"], receipt["review_seconds"]
    if (not isinstance(reviewer, str) or not reviewer.strip() or len(reviewer) > 120 or
            type(seconds) not in (int, float) or not 0 < seconds <= 86400):
        raise ValueError("Source review must identify the independent reviewer and elapsed seconds.")
    obligations = receipt["obligations"]
    if not isinstance(obligations, dict) or set(obligations) != set(OBLIGATIONS):
        raise ValueError("Source review must cover every common obligation.")
    for name in OBLIGATIONS:
        row = obligations[name]
        if not isinstance(row, dict) or set(row) != {"status", "basis", "lines", "reason"}:
            raise ValueError(f"Invalid source review entry for {name}.")
        if row["status"] not in STATUSES or row["basis"] not in BASES:
            raise ValueError(f"Invalid source review status or basis for {name}.")
        lines, reason = row["lines"], row["reason"]
        if (not isinstance(lines, list) or not 1 <= len(lines) <= 25 or
                any(not isinstance(pair, list) or len(pair) != 2 or
                    any(type(number) is not int for number in pair) or
                    not 1 <= pair[0] <= pair[1] <= line_count for pair in lines) or
                not isinstance(reason, str) or not reason.strip() or len(reason.encode()) > 5500):
            raise ValueError(f"Source review requires valid source ranges and reasoning for {name}.")


def gaps(receipt):
    return [name for name in OBLIGATIONS if receipt["obligations"][name]["status"] != "verified"]


def revision_feedback(receipt):
    rows = receipt["obligations"]
    blocks = []
    for name in gaps(receipt):
        row = rows[name]
        places = ", ".join(f"{start}-{end}" for start, end in row["lines"][:3])
        reason = row["reason"].encode()[:600].decode("utf-8", errors="ignore")
        blocks.append(f"{name} ({row['status']}, source lines {places}): {reason}")
    return "Public builds and observations passed. The common source review requires repair:\n" + "\n".join(blocks)
