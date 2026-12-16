from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
pin, executable, *matrix = sys.argv[1:]
output = root / "raw" / "matrix" / pin
output.mkdir(parents=True)
print("case\tparse-entry\tcheck-entry\tparse-status\tcheck-status\tdiagnostic", flush=True)
for row in (root / (matrix[0] if matrix else "matrix.tsv")).read_text().splitlines():
    name, parse, check, seed = row.split("\t")
    cmd = [str(Path(executable).resolve()), parse, check, str(root / "cases" / (name + ".pank"))]
    if seed != "-":
        cmd.append(seed)
    out = output / (name + "-" + check)
    out.mkdir()
    result = subprocess.run(cmd, capture_output=True)
    (out / "check.command").write_text("\n".join(cmd) + "\n")
    (out / "check.stdout").write_bytes(result.stdout)
    (out / "check.stderr").write_bytes(result.stderr)
    (out / "check.status").write_text(str(result.returncode) + "\n")
    assert result.returncode == 0, (cmd, result)
    lines = result.stdout.decode().splitlines()
    status = lines[0].split()[0].split("=")[1]
    checking, diagnostic = "-", lines[0].split()[1]
    if len(lines) > 1:
        checking = lines[1].split()[0].split("=")[1]
        diagnostic = lines[1].split()[1]
    print(name, parse, check, status, checking, diagnostic, sep="\t", flush=True)
