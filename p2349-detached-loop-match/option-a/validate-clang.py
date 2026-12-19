from pathlib import Path
import glob
import os
import subprocess
import sys
p = Path(__file__).parent
clang, = sorted(glob.glob("/workspace/p1544-6afecbd5/repo/.deps/toolchains/*/*/bin/clang"))
for name in sys.argv[1:]:
    source = p / "candidate-exact" / (name + ".c")
    for opt in ("-O0", "-O2", "-O1-sanitize"):
        options = [opt] if opt != "-O1-sanitize" else [
            "-O1", "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
        ]
        exe = source.with_name(source.stem + ".clang" + opt)
        cc = subprocess.run([clang, "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror",
                             *options, str(source), "-o", str(exe)],
                            capture_output=True, check=True, timeout=30)
        run = subprocess.run([str(exe)], capture_output=True, check=True, timeout=10,
                             env={**os.environ, "ASAN_OPTIONS": "detect_leaks=1"})
        msg = run.stdout.decode().replace("\n", " ").rstrip()
        assert not run.stderr, run.stderr
        if source.stem.endswith(".observed"):
            assert msg == "read=0 read=1 return=73 return=211", msg
        print(name, opt, "PASS", msg)
