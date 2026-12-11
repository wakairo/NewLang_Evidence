"""Compare exact old sources without treating their old backend status as law."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys

trial=Path(__file__).resolve().parent
root=trial/"source"
tests=root/"tests"
out=Path(sys.argv[1]).resolve()
out.mkdir()
base=trial/"raw/baseline/newlangc"
candidate=trial/"release-final/newlangc"
sys.dont_write_bytecode=True

paths=[
    "p1632/source/comparison-statement.nl",
    "p1638/source/two-usize-early-return.nl",
    "p1643/source/reversed-early-return.nl",
    "p1643/source/unsupported-one-return.nl",
    "p504/if_true.nl", "p504/if_false.nl", "p504/unknown.nl",
    "p2140/terminating-arm.nl", "p2155/source/predicate-only.nl",
]
fixtures={name:(tests/name).read_bytes() for name in paths}
source=(tests/"p2067/direct.nl").read_text().replace("    retained\n","    usize(17) < usize(3)\n")
fixtures["p2067/outside-profile-0"]=source.encode()
p2071=runpy.run_path(str(tests/"p2071/run.py"))
source=next(source for name,source,*_ in p2071["positives"](
    (tests/"p2071/named.nl").read_text()) if name=="compare-bound-1")
fixtures["p2071/conditional-comparator"]=source.replace(
    "    retained\n", "    if (retained) { retained } else { retained }\n").encode()
p1645=runpy.run_path(str(tests/"p1645/run.py"))
for name, text in p1645["fixtures"](tests/"p1645/source"):
    if name!="remainder":
        fixtures["p1645/"+name]=text.encode()
p1654=runpy.run_path(str(tests/"p1654/run.py"))
sources=[tests/name for name in (
    "p1654/selection.nl","p1654/discard.nl","p1658/local-let.nl",
    "p1662/local-let.nl","p1668/divide.nl","p1668/remainder.nl",
)]
for name,text,verify in (*p1654["fixtures"](*(x.read_text() for x in sources[:4])),
                          *p1654["joined_fixtures"](*(x.read_text() for x in sources[4:]))):
    if verify==p1654["scope"]:
        fixtures["p1654/"+name]=text.encode()
p2077=runpy.run_path(str(tests/"p2077/run.py"))
plain=p2077["two_quantity_source"](14,15)
terminal=p2077["two_quantity_source"](14,15,terminal_return=True)
for label, source, edit in (
    ("inline-actual",plain,("available, width","available, usize(15)")),
    ("reversed-formals",plain,("free < width","width < free")),
    ("different-comparison",plain,("free < width","free == width")),
    ("terminal-reversed",terminal,("free < width","width < free")),
    ("terminal-equality",terminal,("free < width","free == width")),
    ("terminal-inline-actual",terminal,("available, width","available, usize(15)")),
    ("terminal-local-prefix",terminal,("    return free < width;","    let copied = free;\n    return copied < width;")),
    ("terminal-unreachable-item",terminal,("    return free < width;","    return free < width;\n    unit;")),
):
    fixtures["p2077/"+label]=source.replace(*edit).encode()

rows=[]
for name,data in fixtures.items():
    directory=out/name
    directory.mkdir(parents=True)
    case=directory/"input.nl"
    case.write_bytes(data)
    outcomes=[]
    for label,tool in (("base",base),("candidate",candidate)):
        for mode, opts in (("check",["--check"]),("emit",[])):
            argv=[str(tool),*opts,str(case)]
            result=subprocess.run(argv,capture_output=True,check=False,timeout=30)
            (directory/f"{label}-{mode}.stdout").write_bytes(result.stdout)
            (directory/f"{label}-{mode}.stderr").write_bytes(result.stderr)
            outcomes.append({"command":argv,"status":result.returncode})
    print(name,*(r["status"] for r in outcomes))
    rows.append({"case":name,"sha256":hashlib.sha256(data).hexdigest(),"runs":outcomes})
assert all([r["status"] for r in row["runs"]]==[0,4,0,0] for row in rows), rows
(out/"counts.json").write_text(json.dumps(rows,indent=2)+"\n")
print(f"{len(rows)} observations, {len(set(r['sha256'] for r in rows))} distinct old refusals")
