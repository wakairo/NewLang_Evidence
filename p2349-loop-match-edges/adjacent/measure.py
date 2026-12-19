from pathlib import Path
import shlex
import subprocess
import sys
p = Path(__file__).parent
tag, binary = sys.argv[1:3]
out = p / tag
out.mkdir(exist_ok=False)
for source in sorted(p.glob("*.nl")):
    stops = []
    for stage, args in (("check", ["--check"]), ("c17", [])):
        cmd = [binary, *args, str(source)]
        run = subprocess.run(cmd, capture_output=True, timeout=15)
        (out / (source.stem + "." + stage + ".stdout")).write_bytes(run.stdout)
        (out / (source.stem + "." + stage + ".stderr")).write_bytes(run.stderr)
        stops.append(f"{stage} {run.returncode} {len(run.stdout)}B {run.stderr.decode().strip()}")
        if stage == "c17" and run.returncode == 0:
            cfile = out / (source.stem + ".c")
            cfile.write_bytes(run.stdout)
            for opt in ("-O0", "-O2"):
                exe = out / (source.stem + opt)
                gcc = subprocess.run(["gcc", "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror", opt,
                                      str(cfile), "-o", str(exe)], capture_output=True, timeout=15)
                (out / (source.stem + opt + ".gcc.stderr")).write_bytes(gcc.stderr)
                if gcc.returncode == 0:
                    native = subprocess.run([str(exe)], capture_output=True, timeout=5)
                    (out / (source.stem + opt + ".native.stdout")).write_bytes(native.stdout)
                    (out / (source.stem + opt + ".native.stderr")).write_bytes(native.stderr)
                    stops.append(f"{opt} GCC {gcc.returncode} native {native.returncode}")
                else:
                    stops.append(f"{opt} GCC {gcc.returncode} {gcc.stderr.decode().strip()}")
    print(f"{source.name} {' | '.join(stops)}")
