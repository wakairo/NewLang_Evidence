"""Verify the fixed original C17 artifacts with their allocation traces."""

import os
from pathlib import Path
import re
import subprocess
import sys


def run(command, output):
    environment = os.environ | {"P2507_FAIL": "0", "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1",
                                "UBSAN_OPTIONS": "halt_on_error=1"}
    result = subprocess.run(command, env=environment, capture_output=True, text=True, timeout=120)
    output.with_suffix(output.suffix + ".stdout").write_text(result.stdout)
    output.with_suffix(output.suffix + ".stderr").write_text(result.stderr)
    assert result.returncode == 0 and not result.stderr, (command, result)
    return result.stdout.split()


def live_trace(events):
    live = set()
    allocated = released = 0
    for event in events:
        match = re.fullmatch(r"([AF])(\d+)(?::\d+(?:x\d+)?)?", event)
        assert match, event
        kind, index = match.group(1), int(match.group(2))
        if kind == "A":
            allocated += 1
            assert allocated == index and index not in live, (index, live)
            live.add(index)
        else:
            live.remove(index)
            released += 1
    assert not live and allocated == released, live
    return allocated


def main(trace, originals, output, *hosts):
    directory = Path(output)
    directory.mkdir(exist_ok=True)
    print("source\thost\toptimization\tsanitizer\tallocations\treleases\ttrace")
    for name, count in (("G07", 14), ("V07", 18), ("S30", 3)):
        generated = Path(originals) / (name + ".c")
        expected = None
        for host in hosts:
            for opt in ("-O0", "-O2"):
                for sanitizer, flags in (("none", []), ("asan-ubsan", ["-fsanitize=address,undefined",
                             "-fno-sanitize-recover=all", "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"])):
                    key = f"{name}.{Path(host).name}.{opt[1:]}.{sanitizer}"
                    executable = directory / key
                    run([host, "-std=c17", "-Wall", "-Wextra", "-Werror", opt, *flags, generated, trace,
                         "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free", "-o", executable],
                        directory / (key + ".build"))
                    events = run([executable], directory / (key + ".native"))
                    assert live_trace(events) == count, (name, events)
                    if expected is None:
                        expected = events
                    assert expected == events, (key, expected, events)
                    print(name, Path(host).name, opt, sanitizer, count, count, " ".join(events),
                          sep="\t", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
