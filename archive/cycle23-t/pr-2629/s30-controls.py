"""Run the unmodified public S30 and its published allocation oracle."""

import argparse
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory


S30_SHA256 = "b666ea30e871eb9e10e7ebf320f11eac6eb5981c5a38b04bdef8cbf11595498a"
ALLOC_WRAPPERS = "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=aligned_alloc,--wrap=free"


def clean_output(text, source, temporary):
    return text.replace(str(source), source.name).replace(str(temporary) + "/", "")


def native(measure, directory, allocator, opt):
    binary = directory / "s30-native"
    build, log = measure.execute([measure.GCC, "-std=c17", "-pedantic-errors", opt,
                                  directory / "out.c", ALLOC_WRAPPERS, allocator, "-o", binary],
                                 directory)
    result = {"build": build, "build_output": clean_output(log, allocator, directory),
              "oracle_match": False}
    if build["rc"] == 0:
        run, log = measure.execute([binary], directory, wall_limit=30)
        counts = re.search(r"ALLOC=(\d+) FREE=(\d+)", log)
        observed = tuple(map(int, counts.groups())) if counts else None
        result.update(run=run, run_output=clean_output(log, allocator, directory), allocation_counts=observed,
                      oracle_match=run["rc"] == 0 and observed == (3, 3))
    return result


def ordinary(measure, binary, source, allocator, destination):
    with TemporaryDirectory(dir=destination) as temp:
        directory = Path(temp)
        check, check_log = measure.execute([binary, "--check", source], directory)
        emit, emit_log = measure.execute([binary, "--emit-c17-to", "out.c", source], directory)
        generated = directory / "out.c"
        result = {"check": check, "check_output": clean_output(check_log, source, directory),
                  "emit": emit, "emit_output": clean_output(emit_log, source, directory),
                  "c_present": generated.is_file()}
        if check["rc"] == 0 and emit["rc"] == 0 and generated.is_file():
            code = generated.read_bytes()
            result["c_sha256"] = sha256(code).hexdigest()
            identity = re.search(rb"sha256:[a-f0-9]{64}", code[:4096])
            if identity:
                result["generated_source_identity"] = identity.group().decode()
            result["native"] = {opt: native(measure, directory, allocator, opt) for opt in ("-O0", "-O2")}
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("helper", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("allocator", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.helper.resolve(strict=True).parent))
    measure = import_module(args.helper.stem)
    source = args.source.resolve(strict=True)
    allocator = args.allocator.resolve(strict=True)
    assert sha256(source.read_bytes()).hexdigest() == S30_SHA256
    binaries = {"baseline": args.baseline.resolve(strict=True),
                "candidate": args.candidate.resolve(strict=True)}
    data = {"source_sha256": S30_SHA256, "expected_native_allocations_and_frees": 3}
    for label, binary in binaries.items():
        data[label] = ordinary(measure, binary, source, allocator, args.destination)
    with (args.destination / "s30-ordinary.json").open("x") as output:
        json.dump(data, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print("S30 ordinary exits", *(tuple(data[label][mode]["rc"] for mode in ("check", "emit"))
                                 for label in binaries), flush=True)

    with TemporaryDirectory(dir=args.destination) as temp:
        result, log = measure.execute([binaries["candidate"], "--audit-summaries", source], temp)
    result.update(source_sha256=S30_SHA256, output=clean_output(log, source, Path(temp)))
    with (args.destination / "s30-audit.json").open("x") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print("S30 candidate audit exit", result["rc"], result["first_error"], flush=True)


if __name__ == "__main__":
    main()
