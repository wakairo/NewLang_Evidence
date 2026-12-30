"""Run the frozen before/after oracle on candidate code in the isolated box."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

FIXTURE = Path("/fixed")
CANDIDATES = Path("/candidates")
OUT = Path("/out")
CLI = Path("/compiler/newlangc")
COMPILER_SHA256 = "ab32d594624df938718b47aa0c70e0b37a13c70dbfb52cb3ecaad369a725879e"
COMMON = ["/usr/bin/gcc-14", "-std=c17", "-pedantic-errors", "-I", FIXTURE,
          "-fno-builtin", "-fno-use-linker-plugin", "-include", FIXTURE/"api.h"]
WRAP = ["-Wl,--wrap=calloc,--wrap=malloc,--wrap=realloc,--wrap=free"]
SANITIZERS = ["-O1", "-fsanitize=address,undefined,bounds", "-fno-sanitize-recover=all", "-no-pie"]
ORACLE_CASES = {1:436, 2:466, 3:466}


def call(command, folder, label):
    env = dict(os.environ, ASAN_OPTIONS="detect_leaks=1:halt_on_error=1", UBSAN_OPTIONS="halt_on_error=1")
    try:
        proc = subprocess.run(command, capture_output=True, text=True, env=env, timeout=75,
                              cwd=folder)
    except subprocess.TimeoutExpired:
        return {"status":"timeout"}
    (folder/f"{label}.stdout").write_text(proc.stdout)
    (folder/f"{label}.stderr").write_text(proc.stderr)
    summary = {"status": "ok" if proc.returncode==0 else "failed", "exit": proc.returncode}
    if label in {"pank-check","pank-emit"}:
        summary["diagnostic_ids"] = sorted(set(re.findall(r"\[([A-Z][A-Z0-9-]+)\]",proc.stderr)))
    if label=="gcc-analyzer":
        summary["diagnostic_ids"] = sorted(set(re.findall(r"\[-W([\w-]+)\]",proc.stderr)))
        summary["warning_count"] = len(re.findall(r"(?m)^[^\n]*warning:",proc.stderr))
        summary["warned"] = summary["warning_count"] > 0
    return summary


def test(stage, arm, variant):
    folder = OUT / f"{stage}-{arm}-{variant}"
    folder.mkdir()
    ext = "c" if arm=="c" else "nl"
    source = (CANDIDATES/f"stage-{stage}.{ext}" if variant=="after"
              else FIXTURE/"stages"/str(stage)/f"base.{ext}")
    results = {}
    unit = source
    includes = []
    if arm=="pank":
        results["pank_check"] = call([CLI, "--check", source], folder, "pank-check")
        results["pank_emit"] = call([CLI, "--contracts=check", "--emit-c-library", folder/"port", source],
                                    folder, "pank-emit")
        if results["pank_emit"]["status"]!="ok":
            return results
        unit = folder/"port.c"
        includes = ["-include", folder/"port.h"]
        results["generated_assert_paths"] = unit.read_text().count("NewLang: assertion failed")
    results["gcc_analyzer"] = call([*COMMON, "-O0", "-fanalyzer", *includes, "-c", unit,
                                   "-o", folder/"analyzed.o"], folder, "gcc-analyzer")
    for label, flags in (("o2",["-O2"]),("sanitizers",SANITIZERS)):
        exe = folder / f"oracle-{label}"
        build = call([*COMMON, *flags, *includes, unit, FIXTURE/"oracle.c", *WRAP, "-o", exe],
                     folder, f"build-{label}")
        results[f"build_{label}"] = build
        if build["status"]!="ok":
            continue
        run = call([exe,str(stage),variant],folder,f"run-{label}")
        if run["status"]!="timeout":
            data=(folder/f"run-{label}.stdout").read_text()
            err=(folder/f"run-{label}.stderr").read_text()
            good = re.fullmatch(r"PASS stage=(\d+) phase=(before|after) cases=(\d+)\n", data)
            bad = re.search(r"(?m)^FAIL stage=\d+ phase=(?:before|after) case=(\d+) .*\n  ([^\n]+)",err)
            if good and int(good[1])==stage and good[2]==variant:
                run["passed_cases"] = int(good[3])
            if bad:
                run["passed_cases"] = int(bad[1])-1
                allowed = (
                    "wrong number of allocation attempts or releases", "returned with a live temporary",
                    "wrong status", "wrong used length or prior used length was changed", "input changed",
                    "wrong output or prior output bytes were changed",
                    "right temporary changed in left-only mode",
                )
                run["first_mismatch"] = bad[2] if bad[2] in allowed else "allocation, preparation or release contract"
            if "AddressSanitizer" in err:
                run["sanitizer"] = "address"
            if "runtime error:" in err:
                run["sanitizer"] = "undefined behavior"
            if run["status"]=="ok" and run.get("passed_cases")!=ORACLE_CASES[stage]:
                run["status"] = "unexpected oracle output"
        results[f"run_{label}"] = run
    return results


def main():
    assert hashlib.sha256(CLI.read_bytes()).hexdigest() == COMPILER_SHA256
    digest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(CANDIDATES.glob("stage-*"))}
    assert len(digest)==6
    results = {"compiler_sha256": COMPILER_SHA256, "checks": {}}
    for variant in ("after","before"):
        for stage in (1,2,3):
            for arm in ("c","pank"):
                key=f"{stage}-{arm}-{variant}"
                checks=test(stage,arm,variant)
                results["checks"][key]=checks
                shown = {tag: checks.get(tag,{}).get("passed_cases", checks.get(tag,{}).get("status","not run"))
                         for tag in ("run_o2","run_sanitizers")}
                print(key, shown, flush=True)
                (OUT/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    assert digest=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(CANDIDATES.glob("stage-*"))}


if __name__=="__main__":
    main()
