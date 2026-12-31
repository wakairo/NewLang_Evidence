"""Finalize independent machine grading, packaging and publication."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from collections import Counter
from decimal import Decimal

from records import PilotError, load, money, now, put, save, sha
from oracle import suite

ROOT = Path(__file__).resolve().parent
STAGES = {"c": "candidate.c", "pank": "candidate.nl"}


def file_digest(file):
    with file.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def archive(destination, files):
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as handle:
        name = Path(handle.name)
    try:
        with tarfile.open(name, "w:gz") as stream:
            for path, member in files:
                if path.is_symlink() or not path.is_file():
                    raise PilotError("The evidence archive accepts regular files only.")
                info = stream.gettarinfo(str(path), arcname=member)
                info.uid = info.gid = info.mtime = 0
                info.uname = info.gname = ""
                info.mode = 0o644
                with path.open("rb") as source:
                    stream.addfile(info, source)
        name.replace(destination)
    finally:
        name.unlink(missing_ok=True)


def stage_candidates(state, stage):
    arm, phase = stage["arm"], stage["phase"]
    base = state / arm / str(phase)
    candidates = []
    if stage["start_snapshot"].get("candidate_sha256"):
        candidates.append({"snapshot": stage["start_snapshot"], "cumulative_usd": "0",
                           "attempt": 0, "action": 0})
    for attempt in sorted(base.glob("[0-9][0-9][0-9][0-9]")):
        for action in sorted(attempt.glob("action-*.json")):
            entry = load(action)
            if entry["snapshot"]["candidate_sha256"]:
                candidates.append(entry | {"attempt": int(attempt.name), "action": int(action.stem[-2:])})
    return candidates


def machine(state, arm, phase, digest, image, seeds):
    destination = state / "machine" / arm / str(phase) / digest
    destination.mkdir(parents=True, exist_ok=True)
    source = destination / STAGES[arm]
    data = (state / "objects" / digest).read_bytes()
    if sha(data) != digest:
        raise PilotError("A source object does not match its recorded digest.")
    put(source, data)
    result = {}
    for section, seedfile in seeds.items():
        out = destination / section
        pointer = out / "current.json"
        if pointer.exists():
            run_path = out / load(pointer)["generation"]
        else:
            out.mkdir(exist_ok=True)
            run_path = out / f"run-{len(list(out.glob('run-*'))) + 1:03d}"
            proc = subprocess.run([sys.executable, str(ROOT / "grade.py"), arm, str(phase),
                                   str(source), str(run_path), "--seed-file", str(seedfile),
                                   "--image", image], capture_output=True)
            put(out / (run_path.name + ".stdout"), proc.stdout)
            put(out / (run_path.name + ".stderr"), proc.stderr)
            if proc.returncode:
                raise PilotError(f"Machine grading failed; see {out / (run_path.name + '.stderr')}.")
            report = load(run_path / "report.json")
            if report.get("grader_environment_unavailable"):
                raise PilotError(f"The grading environment was unavailable. Resume after reading {run_path}.")
            save(pointer, {"generation": run_path.name, "source_sha256": digest})
        result[section] = load(run_path / "report.json")
    return result


def summary(reports, phase):
    if reports:
        keyed = {split: {case["id"]: case["status"] for case in report["checks"]}
                 for split, report in reports.items()}
        points = {check: statuses == ["pass", "pass"]
                  for check, statuses in ((check, [values[check] for values in keyed.values()])
                                          for check in keyed["public"])}
        both = {check: [keyed["public"][check], keyed["sealed"][check]] for check in points}
    else:
        points = {case["id"]: False for case in suite(phase, 0)}
        both = {check: ["no_candidate", "no_candidate"] for check in points}
    groups = {}
    scope = 0
    for group in range(1, phase + 4):
        group_points = [passed for check, passed in points.items() if check[0] == str(group)]
        groups[f"F{group}"] = {"passed": sum(group_points), "total": len(group_points)}
        if scope == group - 1 and all(group_points):
            scope = group
    statuses = {}
    for pair in both.values():
        statuses.setdefault("/".join(pair), 0)
        statuses["/".join(pair)] += 1
    return {"functional_points": sum(points.values()), "functional_total": len(points), "scope": scope,
            "groups": groups, "by_partition_status_pair": statuses,
            "sanitizer_pass_by_partition": {part: report["sanitized_diagnostic_checks_passed"]
                                            for part, report in reports.items()},
            "compile_classification": "requires_independent_review" if (
                reports and not all(report["normal_build_available"] for report in reports.values()))
                else ("none" if reports else "no_candidate")}


def independent_packages(state, stages):
    """Assemble separate first-pass inputs. No costs, claims of success, or other grader's result."""
    base = state / "review"
    catalogs = {"code-first": [], "evidence-first": []}
    for stage in stages:
        arm, phase = stage["arm"], stage["phase"]
        for index, candidate in enumerate(stage["candidates"], 1):
            label = f"{arm}/{phase}/candidate-{index:03d}"
            manifest = candidate["snapshot"]
            for role, catalog in catalogs.items():
                folder = base / role / label
                for name, digest in manifest["files"].items():
                    if role == "code-first" and name.startswith("evidence/"):
                        continue
                    payload = (state / "objects" / digest).read_bytes()
                    if sha(payload) != digest:
                        raise PilotError("A candidate proof object did not match its digest.")
                    put(folder / name, payload)
                catalog.append({"label": label, "source_sha256": manifest["candidate_sha256"],
                                "snapshot_sha256": manifest["manifest_sha256"]})
    for role, catalog in catalogs.items():
        save(base / role / "index.json", catalog)
        put(base / role / "AUDIT.md", (ROOT / "AUDIT.md").read_bytes())
        put(base / role / "TASK.md", (ROOT / "TASK.md").read_bytes())
        if any(item["phase"] == 2 for item in stages):
            put(base / role / "change.txt", load(state / "released-seal.json")["change"].encode())
        role_root = base / role
        destination = state / f"{role}.tar.gz"
        archive(destination, [(file, file.relative_to(role_root).as_posix())
                              for file in sorted(role_root.rglob("*")) if file.is_file()])


def finish(state, preparation, image, seal_bytes, finals, mock):
    result_archive = state / "pilot-result.tar.gz"
    complete = state / "complete.json"
    if complete.exists():
        if result_archive.is_file() and file_digest(result_archive) == load(complete)["sha256"]:
            return result_archive
        raise PilotError("The completed archive has changed; restore the bytes recorded in complete.json.")
    # Freeze all author phases before deriving the independent case list or exposing the change.
    if sha(seal_bytes) != load(state / "run.json")["frozen"]["seal_sha256"]:
        raise PilotError("The original seal bytes changed.")
    seal = json.loads(seal_bytes)
    put(state / "released-seal.json", seal_bytes)
    seeds = state / "seeds"
    put(seeds / "public.txt", b"0\n")
    put(seeds / "sealed.txt", f"{seal['seed']}\n".encode())
    scores = []
    for stage in finals:
        arm, phase = stage["arm"], stage["phase"]
        stages = stage_candidates(state, stage)
        cached = {}
        for candidate in stages:
            digest = candidate["snapshot"]["candidate_sha256"]
            if digest not in cached:
                cached[digest] = summary(machine(
                    state, arm, phase, digest, image,
                    {name: seeds / f"{name}.txt" for name in ("public", "sealed")}), phase)
            candidate["functional"] = cached[digest]
        last = stage["snapshot"].get("candidate_sha256")
        first = {}
        for candidate in stages:
            for scope in range(1, candidate["functional"]["scope"] + 1):
                first.setdefault(f"F1..F{scope}", {"source_sha256": candidate["snapshot"]["candidate_sha256"],
                    "attempt": candidate["attempt"], "cumulative_usd": candidate["cumulative_usd"]})
        scores.append(stage | {"candidates": stages, "first_functional_scope": first,
                               "final_functional": cached[last] if last else summary({}, phase)})
    result = {"stages": scores, "cost_usd": money(sum(Decimal(item["spent_usd"]) for item in scores)),
              "mode": "mock" if mock else "paid", "human_or_independent_assurance": "awaiting_review",
              "time": now()}
    save(state / "report.json", result)
    independent_packages(state, scores)
    allowed_roots = {"c", "pank", "objects", "machine", "seeds"}
    core = {"run.json", "report.json", "released-seal.json", "code-first.tar.gz", "evidence-first.tar.gz"}
    files = [(file, "run/" + file.relative_to(state).as_posix()) for file in sorted(state.rglob("*"))
             if file.is_file() and (file.name in core and file.parent == state or
               file.relative_to(state).parts[0] in allowed_roots and
               "work" not in file.relative_to(state).parts)]
    files.extend((file, "preparation/" + file.relative_to(preparation).as_posix())
                 for file in sorted(preparation.rglob("*")) if file.is_file())
    # Bind all input and output bytes, including raw diagnostics and the tool preparation receipt.
    index = state / "CONTENTS.json"
    save(index, {name: file_digest(file) for file, name in files})
    files.append((index, "CONTENTS.json"))
    archive(result_archive, files)
    save(complete, {"sha256": file_digest(result_archive), "time": now()})
    return result_archive


def clean_for_push(artifact):
    secrets = [os.environ.get(name, "").encode() for name in
               ("PANK_PILOT_OPENAI_KEY", "OPENAI_API_KEY", "GH_TOKEN", "GITHUB_TOKEN")]
    key_pattern = re.compile(rb"\b(?:sk-(?:proj-)?[A-Za-z0-9_-]{22,}|gh[pousr]_[A-Za-z0-9_]{25,})")
    with tarfile.open(artifact) as stream:
        for member in stream:
            with stream.extractfile(member) as handle:
                # Nested auditor bundles contain the same source/evidence objects separately.
                if member.name.endswith(".tar.gz"):
                    continue
                data = handle.read()
            if any(secret and secret in data for secret in secrets) or key_pattern.search(data):
                raise PilotError("A credential-like value was found in the public archive; review it locally.")


def publish(repo, run_id, artifact):
    """Publish a completed archive to a new evidence branch, without touching the user's index."""
    if artifact.stat().st_size > 90 * 1024 * 1024:
        raise PilotError("Raw evidence exceeds 90 MiB; publish a split archive after review.")
    clean_for_push(artifact)
    repo = repo.resolve()
    remote = subprocess.check_output(["git", "remote", "get-url", "origin"], cwd=repo, text=True).strip()
    if remote.rstrip("/") not in {"https://github.com/wakairo/NewLang_Evidence.git",
                                  "https://github.com/wakairo/NewLang_Evidence",
                                  "git@github.com:wakairo/NewLang_Evidence.git"}:
        raise PilotError("The publication checkout must point to wakairo/NewLang_Evidence.")
    branch = f"refs/heads/archive/{run_id}"
    digest = file_digest(artifact)
    path = f"cycle32/v/pilot-runs/{run_id}/pilot-result.tar.gz"
    existing = subprocess.check_output(["git", "ls-remote", "origin", branch], cwd=repo, text=True).strip()
    if existing:
        head = existing.split()[0]
        subprocess.run(["git", "fetch", "origin", branch], cwd=repo, check=True, capture_output=True)
        recorded = subprocess.check_output(["git", "show", f"{head}:{path}.sha256"], cwd=repo)
        if recorded.decode().split()[0] != digest:
            raise PilotError("This Evidence branch already contains a different archive.")
        with subprocess.Popen(["git", "cat-file", "blob", f"{head}:{path}"],
                              cwd=repo, stdout=subprocess.PIPE) as blob:
            archived_digest = hashlib.file_digest(blob.stdout, "sha256").hexdigest()
            if blob.wait() != 0 or archived_digest != digest:
                raise PilotError("The Evidence archive does not match its recorded digest.")
    else:
        with tempfile.TemporaryDirectory(prefix="pank-pilot-publish-") as work:
            temporary = Path(work) / "evidence"
            subprocess.run(["git", "worktree", "add", "--detach", str(temporary), "HEAD"],
                           cwd=repo, check=True, capture_output=True)
            try:
                target = temporary / path
                target.parent.mkdir(parents=True)
                shutil.copyfile(artifact, target)
                put(target.with_suffix(".gz.sha256"), (digest + "  pilot-result.tar.gz\n").encode())
                subprocess.run(["git", "add", "--", str(target.parent)], cwd=temporary, check=True)
                subprocess.run(["git", "commit", "-m", f"Archive {run_id} pilot evidence"],
                               cwd=temporary, check=True)
                head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=temporary, text=True).strip()
                subprocess.run(["git", "push", "origin", f"HEAD:{branch}"], cwd=temporary, check=True)
            finally:
                subprocess.run(["git", "worktree", "remove", str(temporary)], cwd=repo, check=False)
    verified = subprocess.check_output(["git", "ls-remote", "origin", branch], cwd=repo, text=True).split()
    if not verified or verified[0] != head:
        raise PilotError("GitHub did not confirm the Evidence ref.")
    print(f"https://github.com/wakairo/NewLang_Evidence/tree/{head}/cycle32/v/pilot-runs/{run_id}")
