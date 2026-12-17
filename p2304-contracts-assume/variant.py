import os
from pathlib import Path
import re
import runpy
from shutil import which

root = Path(__file__).resolve().parent
repo = root / "source"
checker = root / "build" / "newlangc"
observer = root / "build" / "p2227_observe"
frozen = root / "frozen-variant"
source = frozen / "source.pank"
test = runpy.run_path(str(repo / "tests/p2304/run.py"))
support = test["SUPPORT"]
success = support["success"]
for tool in ("gcc", "clang"):
    host = which(tool)
    assert host
    raw = frozen / tool
    raw.mkdir()
    test["positive"](raw, source, checker, observer, host, "none", "observed", 19)
    owned = (raw / "owned.stdout").read_bytes()
    fns, _ = support["checked_names"](owned)
    details = rf"(static size_t nl_fn_{fns['mark']}\(const size_t (nl_local_\d+)\)\n\{{\n)"
    for mode in ("check", "assume"):
        c17 = (raw / (mode + "-stdout.stdout")).read_text()
        instrumented, count = re.subn(details, lambda m: m[0] +
                                    f'    printf("actual %zu\\n", {m[2]});\n',
                                    c17)
        assert count == 1
        instrumented = '#include <stdio.h>\n' + instrumented
        support["native"](raw, source, host, "none", mode + "-order",
                          instrumented.encode(), b"actual 76\nactual 4\n")
    print(tool, "strict O0/O2, result 19, actual order 76 then 4")
