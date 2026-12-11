from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import tempfile

work = Path(sys.argv[1])
hosts = sys.argv[2:]
rows = [r for r in json.loads((work/"classification.json").read_bytes())
        if "previous_sha" in r]
flags = ["-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror"]

def run(row):
    receipts = []
    with tempfile.TemporaryDirectory() as folder:
        executable = Path(folder) / "plain"
        for host in hosts:
            for opt in ("-O0", "-O2"):
                output = []
                for kind in ("previous", "current"):
                    source = (work / row["source"]).with_suffix(f".{kind}.c")
                    built = subprocess.run([host,*flags,opt,source,"-o",executable],
                                           capture_output=True,timeout=60)
                    assert built.returncode == 0, (source, host, opt, built.stderr)
                    observed = subprocess.run([executable],capture_output=True,timeout=30)
                    output.append((observed.returncode, observed.stdout, observed.stderr))
                assert output[0] == output[1] == (0,b"",b""), (row["source"],host,opt,output)
                receipts.append([Path(host).name,opt])
    print(json.dumps({"source":row["source"],"pristine_both_status_0":receipts}),flush=True)

with ThreadPoolExecutor(2) as pool:
    list(pool.map(run,rows))
print("Fixed pristine C comparison",len(rows),"source files, all PASS",flush=True)
