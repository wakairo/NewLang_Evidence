import json
from pathlib import Path
import sys

baseline, final = (Path(name) for name in sys.argv[1:])
def tests(path):
    return {row["name"] for row in json.loads(path.read_text())["tests"]}

old, new = tests(baseline), tests(final)
added = new - old
removed = old - new
print(f"baseline {len(old)} final {len(new)}")
for name in sorted(added):
    print("added", name)
for name in sorted(removed):
    print("removed", name)
assert not removed
assert added == {
    "p2297_loop_candidate_chain_rollback.unit",
    "p2297_loop_candidate_chain_named_output.unit",
}
