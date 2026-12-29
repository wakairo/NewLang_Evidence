from hashlib import file_digest
from pathlib import Path
import gzip
import json
import subprocess
import sys

root=Path(sys.argv[1]).resolve()
records={}
for line in (root/"MANIFEST.sha256").read_text().splitlines():
    digest, path=line.split("  ",maxsplit=1)
    assert path not in records
    records[path]=digest
tracked=subprocess.check_output(["git","-C",str(root),"ls-files","-z"]).decode().strip("\0").split("\0")
assert set(tracked)==set(records)|{"MANIFEST.sha256"}
sizes=0
for name, digest in records.items():
    path=root/name
    assert path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root)
    with path.open("rb") as f:
        assert file_digest(f,"sha256").hexdigest()==digest,name
    sizes+=path.stat().st_size
metrics=root/"cycle22-review/metrics"
files={"f-public-candidate.tsv.gz":20390,"paired-public-f.jsonl.gz":20389,"t-public-candidate.jsonl.gz":43269}
for name,n in files.items():
    with gzip.open(metrics/name,"rt") as f:
        assert sum(1 for line in f)==n,(name,n)
verified={
    "commit":subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip(),
    "tree":subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD^{tree}"],text=True).strip(),
    "verified_file_count":len(records),"verified_bytes":sizes,"expanded_line_counts":files,
}
print(json.dumps(verified, indent=2))
