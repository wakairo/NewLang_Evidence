from hashlib import sha256
import json
from pathlib import Path
import resource
import sys

from measure import measure, run


home = Path(__file__).resolve().parent
prior = home.parent / "repair-7861016353"
old_stop = home.parent / "prep" / "subspan-order.nl"
driver = home / "build" / "newlangc"
hosts = list(map(Path, sys.argv[1:]))
baselines = home / "first"
report_path = home / "raw" / "final-qualification.jsonl"


def record(result):
    with report_path.open("a") as report:
        print(json.dumps(result), file=report)
    print(json.dumps(result), flush=True)


resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
for manifest in ("manifest.json", "append-manifest.json"):
    inputs = json.loads((baselines / manifest).read_text())
    if manifest == "append-manifest.json":
        inputs["array-write-join-checked.nl"] |= {
            "status": 0, "reason": None, "native": [72, 79, 31, 54],
        }
    for filename, expected in inputs.items():
        record(measure(home, "final", driver, hosts, filename, expected))

filename = "array-call-retained-body.nl"
record(measure(home, "final", driver, hosts, filename, {
    "bytes": 440,
    "sha256": "3a55f93eee1001971fdb14a3c6150028f058c7133d4876c89606829e8eda00ab",
    "status": 0, "reason": None,
}))
assert sha256(old_stop.read_bytes()).hexdigest() == (
    "ac767147f935c7d2349b9f98da91c603398e0a582285478fc79d7a1c2d84da4a"
)
sys.path.insert(0, str(prior))
from replay import observe

private = home / "private-final-order-replay"
observe(private, driver, old_stop, hosts, 0)
original_c = prior / "raw" / "order-replay" / "repair" / "subspan-order" / "generated.c"
assert (private / "generated.c").read_bytes() == original_c.read_bytes()
record({"original_order": "CHECK, ordinary and named C17, GCC and Clang O0/O2 all passed",
        "same_c17_as_previous_repair": sha256(original_c.read_bytes()).hexdigest()})

# Compare the old experimental driver against the fixed driver using the
# identical public historical sources, command modes and paths.
frozen = home / "raw" / "frozen-opt-in"
frozen.mkdir()
checked = {}
for profile in ("p534", "p541"):
    directory = home / "source" / "tests" / profile
    cases = json.loads((directory / "frozen.json").read_text())["cases"]
    for name, expected in cases.items():
        path = directory / f"{name}.nl"
        assert sha256(path.read_bytes()).hexdigest() == expected["sha256"]
        for mode, flags in (("check", ("--check",)), ("c17", ())):
            label = f"{profile}-{name}-{mode}"
            old = run(frozen, label + "-old", prior / "build" / "newlangc_p534", *flags, path)
            new = run(frozen, label + "-new", home / "build" / "newlangc_p534", *flags, path)
            assert (old.returncode, old.stdout, old.stderr) == (
                new.returncode, new.stdout, new.stderr), (label, new)
            checked[label] = new.returncode
record({"frozen_opt_in_identical": checked})
