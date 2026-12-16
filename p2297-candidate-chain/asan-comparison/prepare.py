import hashlib
import json
from pathlib import Path
import shlex
import shutil
import subprocess

scratch = Path(__file__).resolve().parent
build = scratch.parent / "build-address"
repo = Path.cwd()
baseline = "ee596c6886d90ae1f7b337517bd1441cd26e0723"
current = "9a0afd3fa32a5eb75a23fdeed4d87fe8c27de1a2"
assert subprocess.check_output(("git", "rev-parse", "HEAD"), text=True).strip() == current
changed = subprocess.check_output(
    ("git", "diff", "--name-only", baseline, current, "--", "src"), text=True)
assert changed.splitlines() == ["src/control.c"]
source = scratch / "control.c"
source.write_bytes(subprocess.check_output(("git", "show", f"{baseline}:src/control.c")))
assert source.read_bytes() != (repo / "src/control.c").read_bytes()
cache = dict(
    (line.split(":", 1)[0], line.split("=", 1)[1])
    for line in (build / "CMakeCache.txt").read_text().splitlines()
    if line.startswith(("CMAKE_C_COMPILER:", "CMAKE_AR:", "CMAKE_RANLIB:"))
)
flags = [
    word
    for line in (build / "CMakeFiles/newlang_semantic.dir/flags.make").read_text().splitlines()
    if line.startswith(("C_DEFINES ", "C_INCLUDES ", "C_FLAGS "))
    for word in shlex.split(line.split("=", 1)[1])
]
obj = scratch / "control.c.o"
library = scratch / "libnewlang_semantic.a"
shutil.copyfile(build / library.name, library)
commands = [
    [cache["CMAKE_C_COMPILER"], *flags, f"-I{repo / 'src'}", "-c", str(source), "-o", str(obj)],
    [cache["CMAKE_AR"], "r", str(library), str(obj)],
    [cache["CMAKE_RANLIB"], str(library)],
]
for target in ("newlangc", "p2227_observe"):
    recorded = shlex.split((build / f"CMakeFiles/{target}.dir/link.txt").read_text())
    link = [
        str(scratch / target) if part == target else
        str(library) if part == library.name else
        f"--dependency-file={scratch / (target + '.d')}" if part.startswith("--dependency-file=") else
        part for part in recorded
    ]
    assert "-o" in link and str(scratch / target) in link and str(library) in link
    commands.append(link)
assert subprocess.check_output((cache["CMAKE_AR"], "t", str(library)), text=True).splitlines().count(obj.name) == 1
(scratch / "build-commands.json").write_text(json.dumps(commands, indent=2) + "\n")
for argv in commands:
    subprocess.run(argv, check=True, cwd=build)
assert subprocess.check_output((cache["CMAKE_AR"], "t", str(library)), text=True).splitlines().count(obj.name) == 1
files = [source, obj, library, *(scratch / target for target in ("newlangc", "p2227_observe"))]
(scratch / "hashes.txt").write_text("".join(
    f"{hashlib.sha256(item.read_bytes()).hexdigest()}  {item.name}\n" for item in files
))
