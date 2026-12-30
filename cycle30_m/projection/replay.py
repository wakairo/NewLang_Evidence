"""Run bodyless receiver in an independent process and measure encoding size."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory

from producer import make_summary, save_summary

ROOT = Path(__file__).resolve().parent
FIXTURE = ROOT.parent / "fixtures/need.nl"

BASE = {
    "tag": "More", "index": 6, "want": 8, "input_length": 4,
    "returned_occurrence": 12, "tag_occurrence": 12, "owner_occurrence": 12,
    "input_root": "owner-0", "input_generation": 1, "input_still_live": False,
    "result_root": "owner-1", "result_generation": 2,
    "loan_generation": 2, "live_loan": True, "active_loan": 21, "scope": 21,
    "precondition_met": True,
}

def receive(folder, query, pin):
    for file, value in (("caller.json", query), ("pin.json", pin)):
        (folder / file).write_text(json.dumps(value))
    data = check_output(
        [sys.executable, "-I", "receiver.py", "grow.json", "pin.json", "caller.json"],
        cwd=folder, text=True,
    )
    response = json.loads(data)
    return response["decision"], response["reason"]

def cases(folder, pin, summary):
    valid = [
        ("success", {}, "proved", "within_current_length"),
        ("failed_short", {"tag": "Same", "index": 3}, "proved", "within_current_length"),
        ("unneeded_short", {"tag": "Enough", "index": 3}, "proved", "within_current_length"),
        ("failed_long_index", {"tag": "Same"}, "refuted", "outside_current_length"),
        ("unneeded_long_index", {"tag": "Enough"}, "refuted", "outside_current_length"),
        ("stale_generation", {"loan_generation": 1}, "unknown", "stale_owner_generation"),
        ("earlier_result_tag", {"tag_occurrence": 11}, "unknown", "tag_occurrence_does_not_match"),
        ("earlier_result_owner", {"owner_occurrence": 11}, "unknown", "owner_occurrence_does_not_match"),
        ("ended_loan", {"live_loan": False}, "unknown", "missing_live_loan"),
        ("out_of_scope", {"scope": 22}, "unknown", "different_loan_scope"),
        ("alias_not_proved", {"precondition_met": False}, "unknown", "entry_precondition"),
        ("old_owner_still_live", {"input_still_live": True}, "unknown", "input_liveness_disagrees"),
        ("fresh_reuses_origin", {"result_root": "owner-0"}, "unknown", "fresh_region_does_not_match"),
        ("unproved_tag", {"tag": "Other"}, "unknown", "unproved_tag"),
    ]
    results = []
    for name, changes, decision, reason in valid:
        query = BASE | changes
        if query["tag"] in {"Same", "Enough"}:
            query.update(result_root="owner-0", result_generation=1, loan_generation=1, input_still_live=True)
        observed = receive(folder, query, pin)
        assert observed == (decision, reason), (name, observed)
        results.append((name, *observed))
    for name, key, reason in (
        ("wrong_digest", "artifact_sha256", "artifact_pin_mismatch"),
        ("wrong_body", "body_sha256", "body_pin_mismatch"),
        ("wrong_abi", "abi", "schema_or_abi_mismatch"),
    ):
        observed = receive(folder, BASE, pin | {key: "other"})
        assert observed == ("invalid", reason), (name, observed)
        results.append((name, *observed))
    for name, reason in (
        ("missing_effect", "missing_effect_information"),
        ("missing_exit", "incomplete_exit_partition"),
        ("missing_length", "missing_or_inconsistent_owner_relation"),
    ):
        modified = deepcopy(summary)
        if name == "missing_effect":
            del modified["effects_complete"]
        elif name == "missing_exit":
            del modified["cases"]["Enough"]
        else:
            del modified["cases"]["More"]["owners"][0]["length"]
        changed = save_summary(folder / "grow.json", modified)
        observed = receive(folder, BASE, pin | {"artifact_sha256": changed})
        assert observed == ("unknown", reason), (name, observed)
        results.append((name, *observed))
    return results

def main():
    out = Path(sys.argv[1]).resolve()
    out.mkdir()
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        shutil.copyfile(ROOT / "receiver.py", folder / "receiver.py")
        serialized = folder / "grow.json"
        pin = json.loads(check_output(
            [sys.executable, str(ROOT / "producer.py"), str(FIXTURE), str(serialized), "1", "3"],
            text=True,
        ))
        assert set(entry.name for entry in folder.iterdir()) == {"grow.json", "receiver.py"}
        shutil.copyfile(serialized, out / "fixture.summary.json")
        (out / "fixture.pin.json").write_text(json.dumps(pin, indent=2, sort_keys=True) + "\n")
        summary = json.loads(serialized.read_text())
        results = cases(folder, pin, summary)
        (out / "receiver.tsv").write_text(
            "case\tdecision\treason\n" + "".join("\t".join(result) + "\n" for result in results)
        )
        sizes = ["owners\tcases\tcomplete_shape_rows\tbytes\n"]
        for owners in (1, 2, 4, 8, 16):
            for conditions in (3, 5, 9):
                fixture = make_summary(pin["body_sha256"], owners, conditions)
                save_summary(serialized, fixture)
                sizes.append(f"{owners}\t{conditions}\t{owners*conditions}\t{serialized.stat().st_size}\n")
        (out / "sizes.tsv").write_text("".join(sizes))
    print(f"{len(results)} receiver contrasts, 15 size measurements")

if __name__ == "__main__":
    main()
