"""Materialize the minimal historical object pack from the two fixed Git pins."""
import hashlib
import json
from pathlib import Path
import subprocess

root = Path("source").resolve()
output = root / "tests/p634/history"
output.mkdir(parents=True, exist_ok=True)
historical = "2cca0c6118cdf725ee68b48e07fc566b29622230"
witness = "ceeb866f69a7cdd237edf4a7fc4124067d0bfe6b"
arithmetic = "tests/p1492/history/usize_addition-p605.c"
frozen_path = "tests/p605/frozen.json"


def git(*args, data=None):
    return subprocess.run(["git", "-C", root, *args], input=data, check=True,
                          stdout=subprocess.PIPE).stdout


def sha(data):
    return hashlib.sha256(data).hexdigest()


frozen = json.loads(git("show", f"{witness}:{frozen_path}"))
assert frozen["fixed_main"] == historical

tree = git("rev-parse", historical + "^{tree}").decode().strip()
objects = {
    historical: "P605 original commit",
    tree: "P605 original root tree",
}
for path in ("src", "include", "include/newlang"):
    obj = git("rev-parse", f"{historical}:{path}").decode().strip()
    objects[obj] = f"{historical}:{path}"

proof_files = {}
for path, wanted in frozen["adopted_proof_files"].items():
    spec = f"{historical}:{path}"
    data = git("cat-file", "blob", spec)
    assert sha(data) == wanted, path
    blob = git("rev-parse", spec).decode().strip()
    proof_files[path] = blob
    if path == "src/usize_addition.c":
        assert (root / arithmetic).read_bytes() == data
        assert blob == "901f758a9f1b937cdb854c86be42bdaedd32cdad"
    else:
        objects[blob] = spec

preimage = f"{witness}:src/semantic_internal.h"
preimage_blob = git("rev-parse", preimage).decode().strip()
preimage_digest = sha(git("cat-file", "blob", preimage))
assert preimage_blob == "190a401e2eaa7c2508370182247224eb53a300c4"
objects[preimage_blob] = preimage

paths = ["tests/p1098/historical_forward.py", "tests/p634/hash_gate_test.py",
         "tests/p605/integration_test.py", frozen_path, arithmetic]
for name in ("composition-frozen.json", "mixed-frozen.json"):
    path = "tests/p605/" + name
    paths.append(path)
    for source in json.loads(git("show", f"{witness}:{path}"))["cases"]:
        paths.append("tests/p605/" + source)

inputs = {}
for path in sorted(paths):
    spec = f"{witness}:{path}"
    data = git("cat-file", "blob", spec)
    assert (root / path).read_bytes() == data, path
    inputs[path] = sha(data)

pack = git("-c", "pack.compression=9", "pack-objects", "--stdout",
           "--no-reuse-object", "--no-reuse-delta", "--window=0",
           data=("\n".join(objects) + "\n").encode())
(output / "p605.gitpack").write_bytes(pack)
manifest = {
    "proof_commit": historical,
    "proof_tree": tree,
    "proof_blobs": proof_files,
    "preimage_commit": witness,
    "preimage_blob": preimage_blob,
    "preimage_sha256": preimage_digest,
    "pack_sha256": sha(pack),
    "pack_objects": objects,
    "inputs_from_preimage_commit": inputs,
}
(output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(f"{len(objects)} packed Git objects, {len(pack)} bytes, {len(inputs)} existing input files")

