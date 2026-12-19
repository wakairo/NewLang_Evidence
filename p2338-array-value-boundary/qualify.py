from hashlib import sha256
import json
from pathlib import Path
import resource
import sys

from measure import measure, run


def main():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    directory = Path(__file__).resolve().parent
    prior = directory.parent / "repair-7861272509"
    compiler = directory / "build" / "newlangc"
    targets = directory / "source" / "tests" / "p2338"
    hosts = list(map(Path, sys.argv[1:]))
    inputs = json.loads((directory / "first" / "append-manifest.json").read_text())
    for name in ("array-value-write-offset.nl", "array-write-skipped-normal.nl"):
        assert (directory / "first" / name).read_bytes() == (targets / name).read_bytes()
    for name, expected in inputs.items():
        print(json.dumps(measure(directory, "append-final", compiler, hosts, name, expected)),
              flush=True)

    order = directory.parent / "repair-7861016353"
    sys.path.insert(0, str(order))
    from replay import observe
    private = directory / "private-order-replay"
    original = directory.parent / "prep" / "subspan-order.nl"
    assert sha256(original.read_bytes()).hexdigest() == "ac767147f935c7d2349b9f98da91c603398e0a582285478fc79d7a1c2d84da4a"
    observe(private, compiler, original, hosts, 0)
    before = (order / "raw/order-replay/repair/subspan-order/generated.c").read_bytes()
    assert before == (private / "generated.c").read_bytes()
    print(json.dumps({"order_identical_c17": sha256(before).hexdigest(),
                      "source": sha256(original.read_bytes()).hexdigest(),
                      "asserted_values": [21, 1],
                      "hosts": [host.name for host in hosts], "optimization": ["-O0", "-O2"]}))

    frozen = directory / "raw" / "frozen-opt-in"
    frozen.mkdir()
    results = {}
    for profile in ("p534", "p541"):
        origin = targets.parent / profile
        cases = json.loads((origin / "frozen.json").read_text())["cases"]
        for name, expected in cases.items():
            source = origin / f"{name}.nl"
            assert sha256(source.read_bytes()).hexdigest() == expected["sha256"]
            for mode, flags in (("check", ("--check",)), ("c17", ())):
                label = f"{profile}-{name}-{mode}"
                old = run(frozen, label + "-old", prior / "build" / "newlangc_p534", *flags, source)
                new = run(frozen, label + "-new", directory / "build" / "newlangc_p534", *flags, source)
                assert (old.returncode, old.stdout, old.stderr) == (
                    new.returncode, new.stdout, new.stderr), label
                results[label] = new.returncode
    print(json.dumps({"frozen_opt_in_identical": results}))


if __name__ == "__main__":
    main()
