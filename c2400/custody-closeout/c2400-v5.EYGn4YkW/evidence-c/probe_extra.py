from pathlib import Path
import json
import subprocess

out = Path("evidence-c")
original = Path("tests/p2175/all-return-unchanged-arm.nl").read_text()
assert original.count("return u8(61);") == 1
src = out / "p2175-ordinary-read-return.nl"
src.write_text(original.replace("return u8(61);", "return read(destination);"))
source = Path("tests/p2175/owned.c").read_text()
needle = """    NLIfFieldView proof;
    CHECK(choice && choice->terminates && !choice->normal_arms &&
          nl_checked_if_field_view(body, id, &proof) &&"""
assert source.count(needle) == 1
patch = """    NLIfFieldView proof;
    const bool seen = nl_checked_if_field_view(body, id, &proof);
    fprintf(stderr, "IfField view %d, validation %d, IF returned %zu\\n",
            seen, seen ? (int)nl_checked_if_field_validate(body, id, &proof) : -1,
            choice ? (size_t)choice->returned.value : 0);
    CHECK(choice && choice->terminates && !choice->normal_arms &&
          nl_checked_if_field_view(body, id, &proof) &&"""
probe = out / "p2175-probe.c"
probe.write_text(source.replace(needle, patch))
args = json.loads((out / "p2175-result.json").read_text())["source_paths"]
assert args[15] == "tests/p2175/all-return-unchanged-arm.nl", args[15]
skip = {"main.o", "owned.o", "checked_c_node.o", "checked_c_five.o",
        "readonly_u8_consumer_internal.o", "c17_division_usize.o"}
subprocess.run(["gcc", "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                "-O0", "-Iinclude", "-Isrc", "-Itests/p2175", "-c", str(probe),
                "-o", "objects/probe-extra.o"], check=True)
objs = [str(p) for p in sorted(Path("objects").glob("*.o")) if p.name not in skip]
subprocess.run(["gcc", *objs, "-Wl,--wrap=nl_fixed_change", "-Wl,--wrap=realloc",
                "-o", "p2175-probe"], check=True)
for tag, cmd in (
    ("proof-original", ["./p2175-probe", *args]),
    ("proof-read", ["./p2175-probe", *args[:15], str(src), *args[16:]]),
    ("check", ["./newlangc", "--contracts=check", "--check", str(src)]),
    ("emit", ["./newlangc", "--contracts=check", "--emit-c17-to",
              str(out / "p2175-ordinary-read-return.c"), str(src)]),
):
    r = subprocess.run(cmd, capture_output=True, timeout=60)
    (out / f"read-return-{tag}.out").write_bytes(r.stdout)
    (out / f"read-return-{tag}.err").write_bytes(r.stderr)
    print(tag, r.returncode, r.stderr.decode(errors="replace"))
