"""Verify the actual C17 success and allocation failure paths."""

import argparse
import os
from pathlib import Path
import subprocess


CASES = {
    "exact-native": ("A1:40 A2:40 F1 F2", "N1:40", "A1:40 N2:40 F1"),
    "letter_case": ("A1:1 A2:1 F1 F2", "N1:1", "A1:1 N2:1 F1"),
    "holding-same-variant-helper": ("A1:40 A2:40 F1 F2", "N1:40", "A1:40 N2:40 F1"),
    "corresponding": ("A1:40 A2:40 F1 F2", "N1:40", "A1:40 N2:40 F1"),
    "empty": ("",),
    "held": ("A1:40 F1", "N1:40"),
    "explicit-return": ("A1:40 A2:40 F1 F2", "N1:40", "A1:40 N2:40 F1"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("clang", type=Path)
    parser.add_argument("programs", type=Path, nargs="+")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=False)
    exe = args.out / "native"
    print("input\thost\toptimization\tsanitizers\tfailure_index\ttrace")
    for source in args.programs:
        for host in (Path("/usr/bin/gcc-14"), args.clang):
            for opt in ("-O0", "-O2"):
                for sanitizer in ("none", "asan-ubsan"):
                    key = f"{source.stem}.{host.name}.{opt[1:]}.{sanitizer}"
                    flags = ["-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", opt]
                    if sanitizer == "asan-ubsan":
                        flags += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all",
                                  "-fno-omit-frame-pointer", "-fno-pie", "-no-pie"]
                    built = subprocess.run([host, *flags, source, args.trace,
                                           "-Wl,--wrap=malloc,--wrap=calloc,--wrap=free", "-o", exe],
                                           capture_output=True, timeout=90)
                    (args.out / (key + ".build.stderr")).write_bytes(built.stderr)
                    assert built.returncode == 0 and not built.stderr, (key, built)
                    for fail, expected in enumerate(CASES[source.stem]):
                        env = os.environ | {"P2507_FAIL": str(fail),
                                            "ASAN_OPTIONS": "detect_leaks=1:halt_on_error=1",
                                            "UBSAN_OPTIONS": "halt_on_error=1"}
                        run = subprocess.run([exe], env=env, capture_output=True, text=True, timeout=30)
                        (args.out / f"{key}.{fail}.stdout").write_text(run.stdout)
                        (args.out / f"{key}.{fail}.stderr").write_text(run.stderr)
                        assert run.returncode == 0 and not run.stderr, (key, fail, run)
                        assert run.stdout.split() == expected.split(), (key, fail, run.stdout, expected)
                        print(source.stem, host.name, opt, sanitizer, fail,
                              " ".join(run.stdout.split()), sep="\t", flush=True)


if __name__ == "__main__":
    main()
