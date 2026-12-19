from pathlib import Path
import re
import subprocess
import sys

cfile = Path(sys.argv[1]).resolve()
code = cfile.read_text()
# Use the actual generated address's index and the generated returned uint8_t.
def read_pos(match):
    definition, index, read = match.groups()
    return (
        f'{definition}            (void)printf("read=%zu\\n", {index});\n'
        f'{read}'
    )

code, sites = re.subn(
    r"(^\s+const nl_type_\d+ \*const (?:nl_span_\d+) = nl_actual_\d+_0\.data \+ "
    r"(nl_actual_\d+_1);\n[^\n]*\n)(\s*const nl_type_\d+ nl_read_\d+ = \*nl_span_\d+;)",
    read_pos, code, flags=re.MULTILINE,
)
assert sites == 1, f"expected one read site, found {sites}"
code, calls = re.subn(
    r"(^\s*const uint8_t (nl_call_\d+) = nl_fn_\d+\([^\n]+\);\n)",
    lambda match: match.group(1)
    + f'    (void)printf("return=%u\\n", (unsigned){match.group(2)});\n',
    code, flags=re.MULTILINE,
)
assert calls == 2, f"expected two actual scan results, found {calls}"
obs = cfile.with_name(cfile.stem + ".observed.c")
obs.write_text(code)
for opt in ("-O0", "-O2"):
    executable = obs.with_name(obs.stem + opt)
    subprocess.run(["gcc", "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror",
                    opt, str(obs), "-o", str(executable)], check=True, capture_output=True,
                   timeout=15)
    run = subprocess.run([str(executable)], check=True, capture_output=True, timeout=10)
    assert run.stdout == b"read=0\nread=1\nreturn=73\nreturn=211\n", run.stdout
    print(opt, run.stdout.decode().replace("\n", " ").rstrip())
