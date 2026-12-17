from pathlib import Path
import runpy
from shutil import which
import subprocess
import sys

root = Path(__file__).resolve().parent
repo = Path.cwd()
build = repo.parent / "build"
compiler, observer, fragment = (
    build / name for name in ("newlangc", "p2227_observe", "p2297_fragment")
)
runner = runpy.run_path(str(repo / "tests/p2300/run.py"))
support = runner["SUPPORT"]
mode = sys.argv[1]
host = which(mode)
assert host
print(subprocess.run((host, "--version"), check=True, capture_output=True,
                     text=True).stdout.splitlines()[0])

runner["main"](str(compiler), str(observer), str(fragment), host, "none",
               str(root / f"final-native-{mode}"))

frozen = root / "frozen-production-siblings"
for path in sorted(frozen.glob("*.pank")):
    raw = root / "final-sibling-native" / f"{path.stem}-{mode}"
    raw.mkdir(parents=True)
    if path.stem == "initializer-copy":
        assert not support["success"](raw, "check", compiler, "--check", path)
        c17 = support["success"](raw, "emit", compiler, path)
        owned = support["success"](raw, "owned", observer, "--names-only", path)
        data = support["observe_scalar_results"](c17.decode(), owned, {"observed": 19})
        support["native"](raw, path, host, "none", "pristine", c17, b"")
        support["native"](raw, path, host, "none", "observed", data.encode(), b"")
        print(f"{path.stem}: observed=19", flush=True)
    else:
        runner["accept"](raw, path, compiler, observer, host, "none", 19, 2)
        print(f"{path.stem}: observed=19, divisions=2", flush=True)

loans = root / "loan-controls"
for path in sorted(loans.glob("ordinary-copy-*-field-loan.pank")):
    raw = root / "final-loan-native" / f"{path.stem}-{mode}"
    raw.mkdir(parents=True)
    assert not support["success"](raw, "check", compiler, "--check", path)
    code = support["success"](raw, "emit", compiler, path)
    adopted = root / "comparisons" / "adopted-loans" / path.stem / "default.stdout"
    assert code == adopted.read_bytes()
    owned = support["success"](raw, "owned", observer, "--names-only", path)
    instrumented = support["observe_scalar_results"](
        code.decode(), owned, {"old": 1, "observed": 42, "sibling": 7}
    )
    support["native"](raw, path, host, "none", "pristine", code, b"")
    support["native"](raw, path, host, "none", "observed", instrumented.encode(), b"")
    print(f"{path.stem}: old=1, current=42, sibling=7; adopted C bytes identical", flush=True)
