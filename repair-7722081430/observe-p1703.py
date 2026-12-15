"""Exercise the exact C17 from p1703 and report the observed owned bindings."""
import json
from pathlib import Path
import re
import subprocess
import sys

case, owned, output = [Path(arg).resolve() for arg in sys.argv[1:4]]
hosts = [Path(arg) for arg in sys.argv[4:]]
assert len(hosts) == 2
output.mkdir()
generated = (case / "emit.stdout").read_text()
names = owned.read_text()
entry, = re.findall(r"^function main (\d+)$", names, re.M)
size, = re.findall(r"^binding main size (\d+)$", names, re.M)
queue, = re.findall(r"^binding main queue (\d+)$", names, re.M)
chosen, = re.findall(r"^binding main selected (\d+)$", names, re.M)
main_body = f"static void nl_fn_{entry}(void)\n{{\n"
start = generated.index(main_body) + len(main_body)
end = generated.index("\n}\n", start)
insert = generated.rindex("    return;\n", start, end + 1)
for name in [size, queue, chosen]:
    assert f"    const size_t nl_local_{name} = " in generated[start:end]
line = (f'    printf("size=%zu queue=%zu selected=%zu\\n", '
        f'nl_local_{size}, nl_local_{queue}, nl_local_{chosen});\n')
(output / "plain.c").write_text(generated)
(output / "observed.c").write_text("#include <stdio.h>\n" + generated[:insert] + line +
                                  generated[insert:])
records = []
def run(label, arguments):
    cmd = list(map(str, arguments))
    result = subprocess.run(cmd, capture_output=True, timeout=90)
    (output / (label + ".stdout")).write_bytes(result.stdout)
    (output / (label + ".stderr")).write_bytes(result.stderr)
    record = {"label": label, "command": cmd, "status": result.returncode,
              "stdout": result.stdout.decode(), "stderr": result.stderr.decode()}
    records.append(record)
    (output / "observations.json").write_text(json.dumps(records, indent=2) + "\n")
    assert result.returncode == 0 and not result.stderr, record
    return result.stdout

for host, name in zip(hosts, ("gcc", "clang"), strict=True):
    for opt in ("O0", "O2"):
        for kind, expected in (("plain", b""), ("observed", b"size=512 queue=9 selected=9\n")):
            label = f"{name}-{opt}-{kind}"
            binary = output / label
            assert not run(label + "-build", [host, "-std=c17", "-pedantic-errors", "-Wall",
                           "-Wextra", "-Werror", "-" + opt, output / (kind + ".c"), "-o", binary])
            assert run(label + "-native", [binary]) == expected, label
            binary.unlink()
            print(label, expected.decode().strip() or "rc=0 stdout=0")
