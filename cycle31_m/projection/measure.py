"""Measure finite per-owner and per-exit projections using cycle 30's encoder."""

from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from producer import save_summary

WIDTHS = (1, 2, 4, 8)
MINIMUM = 4


def requests(width, slots, independent):
    input_lengths = [MINIMUM] * slots
    requested_lengths = [8 + 2 * i for i in range(width)]
    worlds, expected = [], []
    for mask in range(1 << width):
        occurred = [i for i in range(width) if mask & (1 << i)]
        queries = []
        for slot in range(slots):
            selected = [i for i in occurred if i == slot] if independent else occurred
            sequence = [["actual", slot]] + [["fresh", i] for i in selected]
            length = requested_lengths[selected[-1]] if selected else input_lengths[slot]
            generic = {"slot": slot, "result": "this result", "guard": "this result", "loan": "this result"}
            queries.extend((
                generic | {"kind": "bounds", "index": length - 1},
                generic | {"kind": "owner_and_effects", "origin": sequence[-1], "ended": sequence[:-1]},
            ))
            expected.extend(("proved", "proved"))
            if mask == 0 and slot == 0:
                queries.append(generic | {"kind": "bounds", "index": length})
                queries.append(generic | {"kind": "bounds", "index": length - 1, "loan": "another activation"})
                expected.extend(("refuted", "unknown"))
        worlds.append({"mask": mask, "queries": queries})
    return {"actuals": {"input_lengths": input_lengths, "wants": requested_lengths}, "worlds": worlds}, expected


def summary(width, slots, family, encoding, fixture):
    definition = {
        "schema": "cycle31-relative-owner-experiment-1",
        "fixture": fixture,
        "family": family,
        "conditions": width,
        "encoding": encoding,
        "slots": slots,
        "minimum_length": MINIMUM,
    }
    if encoding == "lower_bound":
        return definition | {"lower_bound": [MINIMUM] * slots}
    independent = family == "independent"
    if encoding != "per_exit":
        return definition | {"actions": [
            {"condition": i, "slot": i if independent else 0,
             "origin": ["fresh", i], "length": ["wants", i]} for i in range(width)
        ]}
    exits = {}
    for mask in range(1 << width):
        state = {"origin": ["actual", 0], "length": ["input_lengths", 0], "ended": []}
        for i in range(width):
            if mask & (1 << i):
                state = {"origin": ["fresh", i], "length": ["wants", i],
                         "ended": state["ended"] + [state["origin"]]}
        exits[str(mask)] = [state]
    return definition | {"exits": exits}


def main():
    out = Path(sys.argv[1]).resolve()
    out.mkdir()
    rows = []
    with TemporaryDirectory() as temporary:
        isolated = Path(temporary)
        script = isolated / "receive.py"
        shutil.copyfile(Path(__file__).with_name("receive.py"), script)
        for family in ("independent", "same_owner"):
            for width in WIDTHS:
                slots = width if family == "independent" else 1
                requests_only, expected = requests(width, slots, family == "independent")
                request_bytes = json.dumps(requests_only, sort_keys=True).encode()
                fixture = sha256(request_bytes).hexdigest()
                request_path = isolated / "request.json"
                response_path = isolated / "response.json"
                encodings = ("factorized", "lower_bound") if family == "independent" else (
                    "per_exit", "ordered", "lower_bound",
                )
                for encoding in encodings:
                    definition = summary(width, slots, family, encoding, fixture)
                    archive = out / f"{family}-{width}-{encoding}.json"
                    pin = save_summary(archive, definition)
                    received = isolated / "artifact.json"
                    shutil.copyfile(archive, received)
                    request_path.write_text(json.dumps(requests_only | {
                        "artifact_sha256": pin, "fixture": fixture,
                    }))
                    subprocess.run([sys.executable, "-I", script.name, received.name,
                                    request_path.name, response_path.name], cwd=isolated, check=True)
                    decisions = json.loads(response_path.read_text())
                    queries = [query for world in requests_only["worlds"] for query in world["queries"]]
                    lost, demand = Counter(), Counter()
                    assert len(decisions) == len(queries) == len(expected)
                    for decision, target, claim in zip(decisions, expected, queries, strict=True):
                        if target == "proved":
                            demand[claim["kind"]] += 1
                            lost[claim["kind"]] += decision != "proved"
                        if encoding != "lower_bound":
                            assert decision == target, (family, width, encoding, claim, decision, target)
                        else:
                            assert decision == target or decision == "unknown"
                    if encoding == "lower_bound":
                        assert lost["bounds"] == (slots * (1 << (width - 1)) if family == "independent"
                                                  else (1 << width) - 1)
                        assert lost["owner_and_effects"] == demand["owner_and_effects"]
                    rows.append((family, width, encoding, archive.stat().st_size, 1 << width,
                                 demand["bounds"], lost["bounds"], demand["owner_and_effects"],
                                 lost["owner_and_effects"], len(expected) - sum(demand.values()), pin))
        with (out / "results.tsv").open("w", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(("family", "conditions", "encoding", "bytes", "worlds",
                             "bounds", "unproved_bounds", "owner_effects", "unproved_owner_effects",
                             "control_queries", "sha256"))
            writer.writerows(rows)


if __name__ == "__main__":
    main()
