from pathlib import Path
import subprocess
import json
import re

root=Path.cwd()
evidence=root.parent/"p2177-phase2"
sources=evidence/"r-materialized"
scratch=evidence/"r-first-p-local-5f72209"
scratch.mkdir(exist_ok=False)
compilers={"base":evidence/"newlangc-baseline","p":evidence/"fast/newlangc"}
bundle=json.loads((root/"tests/r-trial9-native-if/cases.json").read_text())
results=[]
for row in bundle["cases"]:
    ident=row["id"]
    path=sources/"sources"/f"{ident}.nl"
    output=scratch/ident
    output.mkdir()
    receipt={"case":ident}
    for role, binary in compilers.items():
        for action, argv in (("check",[binary,"--check",path]),("c17",[binary,path])):
            x=subprocess.run(argv,capture_output=True,timeout=45)
            (output/f"{role}-{action}.stdout").write_bytes(x.stdout)
            (output/f"{role}-{action}.stderr").write_bytes(x.stderr)
            receipt[f"{role}-{action}"]=[x.returncode,len(x.stdout),
                                           re.findall(r"\[([A-Z0-9-]+)\]",x.stderr.decode())]
    results.append(receipt)
    print(ident,*receipt.values(),flush=True)
(scratch/"results.json").write_text(json.dumps(results,indent=2)+"\n")

