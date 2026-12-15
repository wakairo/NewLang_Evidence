"""Call each emitted helper on every point of its fixed positive interval."""
from pathlib import Path
import re
import subprocess
import sys

fixed = Path(sys.argv[1])
tests = (
    ("u8-difference", "uint8_t", (10, 15), (1, 10), "-"),
    ("u8-product", "uint8_t", (10, 15), (1, 10), "*"),
    ("u8-sum", "uint8_t", (10, 15), (1, 10), "+"),
    ("u8-product-weaker-y", "uint8_t", (10, 15), (1, 11), "*"),
    ("u8-sum-weaker-y", "uint8_t", (10, 15), (1, 11), "+"),
    ("i8-mixed-product", "int8_t", (-10, 2), (-2, 12), "*"),
    ("i16-difference", "int16_t", (-100, 100), (-50, 25), "-"),
    ("u16-sum-max", "uint16_t", (65000, 65520), (1, 15), "+"),
    ("usize-product", "size_t", (512, 1024), (1, 16), "*"),
)

root = Path(sys.argv[2])
root.mkdir()
total = 0
for name, typ, (lo_x, hi_x), (lo_y, hi_y), op in tests:
    owned = (fixed / name / "owned.stdout").read_text()
    [helper] = re.findall(r"^function calculate (\d+)$", owned, re.M)
    raw = (fixed / name / "emit.stdout").read_text()
    count = (hi_x - lo_x + 1) * (hi_y - lo_y + 1)
    work = root / name
    work.mkdir()
    harness = work / "grid.c"
    harness.write_text(
        "#define main qualified_main\n" + raw + "\n#undef main\n"
        "int main(void)\n{\n"
        f"    for (int x = {lo_x}; x <= {hi_x}; ++x) {{\n"
        f"        for (int y = {lo_y}; y <= {hi_y}; ++y) {{\n"
        f"            if ((intmax_t)nl_fn_{helper}(({typ})x, ({typ})y) != "
        f"(intmax_t)x {op} (intmax_t)y) return 1;\n"
        "        }\n    }\n    return 0;\n}\n"
    )
    for cc in sys.argv[3:]:
        for optimization in ("O0", "O2"):
            label = f"{Path(cc).name}-{optimization}"
            exe = work / label
            for stage, argv in (
                ("compile", [cc, "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror",
                             "-" + optimization, str(harness), "-o", str(exe)]),
                ("native", [str(exe)]),
            ):
                result = subprocess.run(argv, capture_output=True, timeout=30)
                (work / f"{label}-{stage}.command").write_text("\n".join(argv) + "\n")
                (work / f"{label}-{stage}.stdout").write_bytes(result.stdout)
                (work / f"{label}-{stage}.stderr").write_bytes(result.stderr)
                (work / f"{label}-{stage}.status").write_text(f"{result.returncode}\n")
                assert not result.returncode and not result.stdout and not result.stderr, result
            exe.unlink()
    total += count
    print(name, count, "PASS")
print(f"PASS {total} input pairs in each of four host/optimization runs")
