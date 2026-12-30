"""Make a private replay which measures two byte reads and their equality predicate."""
from pathlib import Path
import json
import re
import sys

root = Path(__file__).resolve().parent
for group in map(int, sys.argv[1:]):
    source = root/f"p-check-{group}"
    target = root/f"p-marked-{group}"
    target.mkdir()
    callee = json.loads((source/"mapped-pank-private.json").read_text())[0]
    start, end = callee["definition"]
    lines = (source/"port.c").read_text().splitlines()
    introduced = {"compare": 0, "load": 0}
    byte_variables = set()
    for i in range(start-1,end):
        variable = re.fullmatch(r"(\s*(?:const )?(?:uint8_t|_Bool) ([a-zA-Z_]\w*) = )(.+);",lines[i])
        if not variable:
            continue
        prefix,name,rhs = variable.groups()
        marker = None
        if "uint8_t " in prefix:
            byte_variables.add(name)
            if name.startswith("nl_read_") and "*" in rhs:
                marker = "load"
        elif re.search(r" (?:==|!=) ",rhs):
            present = byte_variables.intersection(re.findall(r"\b[a-zA-Z_]\w*\b",rhs))
            if len(present) == 2:
                marker = "compare"
        if marker:
            lines[i]=f"{prefix}(nl_v26_mark_{marker}(), ({rhs}));"
            introduced[marker] += 1
    assert introduced == {"compare": 1, "load": 2}, introduced
    declarations = ["extern void nl_v26_mark_compare(void);", "extern void nl_v26_mark_load(void);"]
    (target/"marked.c").write_text("\n".join(declarations+lines)+"\n")
    (target/"port.h").write_bytes((source/"port.h").read_bytes())
print("Both replay files have two byte-read sites and one byte-predicate site marked.")
