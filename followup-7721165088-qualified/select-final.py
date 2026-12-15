import json
from pathlib import Path
import re
import subprocess

root = Path.cwd().parent
evidence = root / "evidence" / "followup-7721165088" / "qualified"
build = root / "build"
pattern = re.compile(
    r"^(?:cli[.]check_source$|lexer[_.]|syntax[_.]|parser[_.]|"
    r"semantic_(?:type|value_use|loan|failure)[.]unit$|fixed_field_|"
    r"p(?:603|605|634|1117|1208|1875|1968|2099|2109|2119|2137|2140|2143|"
    r"2175|2177|2186|2204|2208|2216|2218|2227|2234|2260|2271)_|"
    r"p(?:1890_runtime_conversion|1914_guarded_narrow_copy|1965_computed_byte_writer|1983_post_loan_readonly|1970_direct_count_writer|1975_named_computed_writer|2003_post_loan_writer_profiles)[.]integration$|"
    r"p990_(?:before_direct_auth|after_true_direct_auth|after_false_direct_auth|"
    r"new_native|negative_sources)[.])")
inventory = subprocess.check_output(["ctest", "--test-dir", build, "--show-only=json-v1"])
(evidence / "final-inventory.json").write_bytes(inventory)
tests = json.loads(inventory)["tests"]
selection = [test for test in tests if pattern.search(test["name"])]
assert selection and all(test.get("command") for test in selection)
(evidence / "final-selection.json").write_text(json.dumps(selection, indent=2) + "\n")
pattern = "^(?:" + "|".join(re.escape(test["name"]) for test in selection) + ")$"
# CTest uses POSIX-style regex and does not accept noncapturing groups.
pattern = pattern.replace("(?:", "(", 1)
print(f"Selected {len(selection)} of {len(tests)} local CTests", flush=True)
result = subprocess.run(["ctest", "--test-dir", build, "-R", pattern, "--parallel", "3",
                         "--no-tests=error", "--output-on-failure",
                         "--output-log", evidence / "ctest-normal-result.log"])
raise SystemExit(result.returncode)
