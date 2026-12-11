import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

IDENTIFIER = r"[A-Za-z_]\w*"
ROW = "public.DeviceSettings.two_writes"
EXPECTED_SOURCE = "8e2703e6eb736a438aab15f4b25835eb8470724dde697000e0a714510e47290f"
EXPECTED_TRACE = "saved_port=7 old_mode=31 old_port=7 port_after=31 mode_after=7 state=31,7\n"
STRICT = ["-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Wpedantic", "-Werror"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def one(pattern, text):
    matches = list(re.finditer(pattern, text, re.MULTILINE))
    if len(matches) != 1:
        raise ValueError(f"expected unique C17 mapping, received {len(matches)} matches: {pattern}")
    return matches[0]


def derive_mapping(source, generated):
    declaration = one(r"struct DeviceSettings \{ (\w+): u8, (\w+): u8 \}", source)
    fields = {name: f"f{index}" for index, name in enumerate(declaration.groups())}
    root = one(rf"^    {IDENTIFIER} (?P<root>{IDENTIFIER}) = \{{ [^}}]+\}};$", generated)
    root_name = root["root"]
    port, mode = fields["port"], fields["mode"]
    read = rf"^    const uint8_t ({IDENTIFIER}) = {root_name}\."
    port_reads = list(re.finditer(read + port + r";$", generated, re.MULTILINE))
    if len(port_reads) != 2:
        raise ValueError("expected initial and final reads of the original port lvalue")
    saved_port, port_after = port_reads
    mode_after = one(read + mode + r";$", generated)

    def change(field, input_binding):
        return one(
            rf"^        uint8_t \*const (?P<pointer>{IDENTIFIER}) = &{root_name}\.{field};\n"
            rf"        \(void\)(?P=pointer);\n"
            rf"        const uint8_t (?P<old>{IDENTIFIER}) = \*(?P=pointer);\n"
            rf"        \*(?P=pointer) = {input_binding};\n"
            rf"        (?P<result>{IDENTIFIER}) = (?P=old);\n"
            rf"    \}}\n    \(void\)(?P=result);\n"
            rf"    const uint8_t (?P<binding>{IDENTIFIER}) = (?P=result);$",
            generated,
        )

    first = change(mode, saved_port[1])
    second = change(port, first["binding"])
    anchor = one(r"^    \(void\)0;\n\}$", generated)
    points = (root, saved_port, first, second, port_after, mode_after, anchor)
    if sorted(point.start() for point in points) != [point.start() for point in points]:
        raise ValueError("C17 roots, final reads or actual Copy forwarding are out of order")

    return {
        "root": root_name,
        "port_field": port,
        "mode_field": mode,
        "saved_port": saved_port[1],
        "old_mode": first["binding"],
        "old_port": second["binding"],
        "port_after": port_after[1],
        "mode_after": mode_after[1],
        "second_pointer": second["pointer"],
        "observer_offset": anchor.start(),
        "c_lines": [generated.count("\n", 0, point.start()) + 1 for point in points],
    }


def observe(generated, mapping):
    key_names = ("saved_port", "old_mode", "old_port", "port_after", "mode_after")
    result_arguments = ", ".join(f"(unsigned){mapping[name]}" for name in key_names)
    root = mapping["root"]
    port = mapping["port_field"]
    mode = mapping["mode_field"]
    offset = mapping["observer_offset"]
    hook = (
        '    (void)printf("saved_port=%u old_mode=%u old_port=%u '
        'port_after=%u mode_after=%u state=%u,%u\\n",\n'
        f"        {result_arguments},\n"
        f"        (unsigned)*(const volatile uint8_t *)&{root}.{port},\n"
        f"        (unsigned)*(const volatile uint8_t *)&{root}.{mode});\n"
    )
    return "#include <stdio.h>\n" + generated[:offset] + hook + generated[offset:]


def main():
    observation, source_path, gcc, clang, private = map(Path, sys.argv[1:])
    authentic = observation / "authentic.c"
    generated = authentic.read_text()
    if digest(source_path) != EXPECTED_SOURCE:
        raise ValueError("public source departed from the pinned fixture")
    source = source_path.read_text()
    mapping = derive_mapping(source, generated)
    forwarded = f'*{mapping["second_pointer"]} = {mapping["old_mode"]};'
    try:
        derive_mapping(source, generated.replace(forwarded, f'*{mapping["second_pointer"]} = 31;'))
    except ValueError:
        pass
    else:
        raise ValueError("mapping admitted a literal in place of the forwarded Copy binding")
    observed = observation / "observed.c"
    observed.write_text(observe(generated, mapping))

    record = {
        "row": ROW,
        "source_sha256": digest(source_path),
        "authentic_c_sha256": digest(authentic),
        "observed_c_sha256": digest(observed),
        "mapping": mapping,
        "wrong_mapping_rejected": True,
        "commands": [],
    }
    output = private / "native-observation.json"

    def run(command, timeout):
        result = subprocess.run(command, text=True, capture_output=True, timeout=timeout)
        record["commands"].append({
            "argv": [str(argument) for argument in command],
            "exit": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
        })
        output.write_text(json.dumps(record, indent=2) + "\n")
        return result

    for compiler_name, compiler in zip(("gcc", "clang"), (gcc, clang), strict=True):
        for optimize in ("-O0", "-O2"):
            for fixture in (authentic, observed):
                binary = observation / f"{compiler_name}-{optimize[1:]}-{fixture.stem}"
                compiled = run([compiler, *STRICT, optimize, fixture, "-o", binary], 18)
                if (compiled.returncode, compiled.stdout, compiled.stderr) != (0, "", ""):
                    raise ValueError(f"{compiler_name} {optimize} {fixture.stem} C17 compile failed")
                actual = run([binary], 5)
                expected_stdout = EXPECTED_TRACE if fixture == observed else ""
                if (actual.returncode, actual.stdout, actual.stderr) != (0, expected_stdout, ""):
                    raise ValueError(f"{compiler_name} {optimize} {fixture.stem} native observation failed")
            print(f"{compiler_name} {optimize} authentic and observed exit0; {EXPECTED_TRACE}", end="")
    print("source/row/C17 carrier mapping verified; counterfeit forwarding rejected")
    print(f"observed C SHA256 {record['observed_c_sha256']}")


if __name__ == "__main__":
    main()
