from pathlib import Path
import re
import shlex
import sys

root = Path(__file__).resolve().parent
build = root / sys.argv[1]
targets = {Path(line).stem for line in
           (build / "CMakeFiles/TargetDirectories.txt").read_text().splitlines()}
normal = {
    "p1123_native.integration", "p1139_native.integration", "p1152_native.integration",
    "p1158_native.integration", "p1176_native.integration",
    "p2287_integer_iteration_and_conversion.integration",
    "p2297_loop_header_range.integration",
}
sanitized = {
    "p1146_01-add-many-first_current.unit",
    "p1146_native.integration",
    "p2331_integer_loops_and_ranges.integration",
    "p2331_width-rollback_named_output.unit",
}
cases = []
owners = set()
for line in (build / "CTestTestfile.cmake").read_text().splitlines():
    match = re.fullmatch(r"add_test\(\[=\[([^\]]+)\]=\] (.*)\)", line)
    if match is None:
        continue
    name, command = match.groups()
    selected = (name.startswith(("p1146_", "p2331_")) or name in normal
                if build.name == "candidate" else name in sanitized)
    if selected:
        cases.append(name)
        owners.update(path.name for arg in shlex.split(command)
                      if (path := Path(arg)).parent == build and path.name in targets)
out = root / "raw"
for name, values in (("names", cases), ("targets", owners)):
    (out / f"{build.name}-{name}.txt").write_text("\n".join(sorted(values)) + "\n")
print(build.name, len(cases), "tests", len(owners), "compiled targets")
