from pathlib import Path
import re
import runpy
import sys

root=Path(sys.argv[1]).resolve()
host,sanitizer=sys.argv[2:]
support=runpy.run_path("tests/p2234/run.py")
native=support["native"]
output=root / ("f-native-" + sanitizer)
output.mkdir()
for label in ("base-matrix", "trial"):
    raw=output / label
    raw.mkdir()
    source=root / "cases" / "fixed-field-f.pank"
    data=(root / "comparisons" / label / source.stem / "named.c").read_text()
    [(ref, owner)] = re.findall(r"uint8_t \*const (nl_local_\d+) = &(nl_local_\d+)\.f1;",data)
    [old] = re.findall(rf"const uint8_t (nl_replace_old_\d+) = \*{ref};",data)
    data, stores = re.subn(
        rf"(^ +\*{ref} = [^;\n]+;$)",
        lambda m: m[0]+f'\n        printf("replace %u %u %zu\\n", (unsigned){old}, (unsigned)*{ref}, {owner}.f0);',
        data, flags=re.M,
    )
    data, reads = re.subn(
        rf"(^    const uint8_t (nl_local_\d+) = {owner}\.f1;$)",
        lambda m: m[0]+f'\n    printf("current %u sibling %zu\\n", (unsigned){m[2]}, {owner}.f0);',
        data, flags=re.M,
    )
    assert stores == reads == 1, data
    native(raw, source, host, sanitizer, "observe", ("#include <stdio.h>\n"+data).encode(),
           b"replace 1 42 0\ncurrent 42 sibling 0\n")
    print(label, host, sanitizer, "strict O0/O2 pass: one replace 1→42, current 42 sibling 0")
