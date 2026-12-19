from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

root=Path(__file__).resolve().parent
compiler=Path(sys.argv[1]).resolve()
out=root/"raw"/sys.argv[2]
out.mkdir(exist_ok=False)
results={}
for src in sorted((root/"first").glob("*.nl")):
    case=out/src.stem
    case.mkdir()
    prior, absent=case/"prior.c", case/"absent.c"
    sentinel=b"/* prior named output */\n"
    prior.write_bytes(sentinel)
    initial=prior.stat()
    row={"source_sha256":sha256(src.read_bytes()).hexdigest(),"source_bytes":src.stat().st_size}
    for name, args in (("check",["--check"]),("emit",[]),("named",["--emit-c17-to",prior]),
                       ("absent",["--emit-c17-to",absent])):
        result=subprocess.run([compiler,*args,src],capture_output=True,timeout=90)
        (case/(name+".stdout")).write_bytes(result.stdout)
        (case/(name+".stderr")).write_bytes(result.stderr)
        row[name]=[result.returncode,len(result.stdout),result.stderr.decode().splitlines()[:1]]
    last=prior.stat()
    row["preserved"]=(prior.read_bytes()==sentinel and initial.st_ino==last.st_ino
                      and initial.st_mtime_ns==last.st_mtime_ns and not absent.exists())
    print(src.stem,row["check"],row["emit"][:2],row["preserved"])
    results[src.stem]=row
(out/"observations.json").write_text(json.dumps(results,indent=2)+"\n")
