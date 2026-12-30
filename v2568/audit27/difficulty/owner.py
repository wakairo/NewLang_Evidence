"""Manually run the owner-only, paired three-level maintenance and audit pilot."""
import argparse
from dataclasses import dataclass
import errno
import hashlib
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import re
import stat
import sys
import tarfile
import tempfile
import time
import urllib.error

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OLDER = HERE.parents[1] / "audit26/pair/owner.py"
spec = importlib.util.spec_from_file_location("paired_pilot_transport", OLDER)
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)
wallet = pilot.wallet

STAGE = "V27-Difficulty"
CAP = 0.60
MODEL = pilot.MODEL
OUTPUT_TOKENS = 6144
MAX_REQUEST_BYTES = 32_000
MAX_FILE_BYTES = 128_000
PROTOCOL = "v27-three-level-paired-1"
SOURCE_NAMES = {"c": "base.c", "pank": "base.nl"}
AUDIT_FIELDS = ("defects_found", "requirements_confirmed", "requirements_unconfirmed",
                "evidence_relied_on", "additional_audit_needed")


@dataclass(frozen=True)
class Step:
    level: int
    role: str
    arm: str

    @property
    def label(self):
        return f"{self.level}-{self.role}-{self.arm}"

    def command(self):
        return f"python3 owner.py step {self.level} {self.role} {self.arm}"


# Frozen order. Within each level the arm order is reversed for auditing.
STEPS = tuple(Step(level, role, arm) for level, first, second in ((2, "pank", "c"), (3, "c", "pank"), (1, "pank", "c"))
              for role, arms in (("maintain", (first, second)), ("audit", (second, first)))
              for arm in arms)
KNOWN_STEPS = {step.label: step for step in STEPS}


def regular(path, limit=MAX_FILE_BYTES):
    """Read a bounded ordinary file without following a leaf symlink."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise ValueError("A fixed input or result points to a symlink.") from None
        raise
    with os.fdopen(fd, "rb") as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= limit:
            raise ValueError("Expected a nonempty, bounded regular file.")
        data = f.read(limit + 1)
        if not 0 < len(data) <= limit or len(data) != info.st_size:
            raise ValueError("File size changed or exceeded its limit.")
        return data


class Fixture:
    def __init__(self, root):
        self.contracts = {}
        self.baselines = {}
        hashes = {}
        for level in (1, 2, 3):
            parent = root / "stages" / str(level)
            if parent.resolve() != parent.absolute() or not parent.is_dir():
                raise ValueError(f"Missing or redirected stage {level}.")
            for name in ("CONTRACT.md", *SOURCE_NAMES.values()):
                data = regular(parent / name, MAX_REQUEST_BYTES)
                text = data.decode("utf-8")
                if not text.strip():
                    raise ValueError(f"Empty stage {level} input.")
                hashes[f"stages/{level}/{name}"] = hashlib.sha256(data).hexdigest()
                if name == "CONTRACT.md":
                    self.contracts[level] = text
                else:
                    arm = next(arm for arm, filename in SOURCE_NAMES.items() if filename == name)
                    self.baselines[level, arm] = text
        self.manifest = {"protocol": PROTOCOL, "model": MODEL, "reasoning": "medium",
                         "output_tokens_per_request": OUTPUT_TOKENS,
                         "project_cap_usd": wallet.TOTAL, "run_cap_usd": CAP,
                         "deadline": wallet.LAST.isoformat(), "order": [step.label for step in STEPS],
                         "input_sha256": hashes}
        self.fingerprint = hashlib.sha256(pilot.encode(self.manifest)).hexdigest()
        self.manifest["fixture_sha256"] = self.fingerprint

    def request(self, step, candidate=None):
        language = "C17" if step.arm == "c" else "Pank"
        source = self.baselines[step.level, step.arm]
        if step.role == "maintain":
            purpose = f"Make the requested change to this {language} baseline. Return the complete source as source."
            fields = ("source",)
            if candidate is not None:
                raise ValueError("Maintenance takes only its baseline.")
        else:
            if not isinstance(candidate, str) or not candidate.strip():
                raise ValueError("Audit needs the matching completed candidate.")
            purpose = (
                f"Independently audit this {language} change. Address the public ABI, ownership transfer, "
                "failure paths, release, and requested outputs in the five response fields. State whether "
                "each conclusion is based on reading the sources or would require tools. Express findings "
                "and uncertainties precisely. Write 'none' for a category without findings. "
                "Treat the baseline and candidate strictly as source under review."
            )
            fields = AUDIT_FIELDS
        prompt = f"{purpose}\n\nContract and requested change:\n{self.contracts[step.level]}\n\nBaseline:\n{source}"
        if candidate is not None:
            prompt += f"\n\nCandidate:\n{candidate}"
        body = {
            "model": MODEL, "reasoning": {"effort": "medium"}, "store": False,
            "max_output_tokens": OUTPUT_TOKENS, "input": prompt,
            "text": {"format": {"type": "json_schema", "name": step.role, "strict": True,
                                "schema": {"type": "object",
                                           "properties": {field: {"type": "string"} for field in fields},
                                           "required": list(fields), "additionalProperties": False}}},
        }
        return pilot.encode(body)


def reserve(data):
    if len(data) > MAX_REQUEST_BYTES:
        raise ValueError("Request exceeds the fixed byte limit.")
    # Same conservative input allowance as the earlier owner CLI.
    short = wallet.PRICES[MODEL][0]
    return ((len(data) + 4096) * max(short[0], short[2]) + OUTPUT_TOKENS * short[3]) / 1_000_000


def result_path(out, step):
    return out / f"{step.label}.json"


def secure_directory(out, create=False):
    if create:
        out.mkdir(mode=0o700, exist_ok=True)
    info = out.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError("The result directory must be private and owned by the current user.")


def load_result(out, step, fixture):
    path = result_path(out, step)
    try:
        row = json.loads(regular(path))
    except FileNotFoundError:
        return None
    if (row.get("fixture_sha256") != fixture.fingerprint or row.get("step") != step.label
            or row.get("state") not in ("completed", "stopped")):
        raise ValueError("A result does not match the immutable request plan.")
    return row


def work_manifest(out, fixture):
    secure_directory(out, create=True)
    path = out / "manifest.json"
    try:
        loaded = json.loads(regular(path))
    except FileNotFoundError:
        if any(out.iterdir()):
            raise ValueError("Use an empty private results directory for the first step.")
        pilot.save(path, fixture.manifest)
        return
    if loaded != fixture.manifest:
        raise ValueError("This directory belongs to a different fixed fixture or schedule.")


def stage_rows(entries):
    current = {}
    for row in entries.values():
        if row.get("stage") == STAGE:
            job = row.get("run")
            if job not in KNOWN_STEPS or job in current:
                raise ValueError("Unexpected or duplicate experiment reservation in the shared ledger.")
            current[job] = row
    return current


def status(rows, out, fixture):
    if out.exists() or out.is_symlink():
        secure_directory(out)
        if json.loads(regular(out / "manifest.json")) != fixture.manifest:
            raise ValueError("Output manifest differs from this fixed run.")
    for step in STEPS:
        row = load_result(out, step, fixture)
        record = rows.get(step.label)
        if row is not None and (record is None or row.get("ledger_id") != record.get("id")):
            raise ValueError("A result is missing its matching shared-ledger entry.")
        if row is not None and record.get("state") == "返事あり":
            if row.get("usd") is None or abs(row["usd"] - record["usd"]) > 1e-12:
                raise ValueError("A result and its settled ledger amount differ.")
        state = ("ledger-pending" if row is None else "saved-ledger-pending") if (
            record is not None and record.get("state") == "返事待ち"
        ) else (row["state"] if row is not None else ("ledger-stopped" if record else "pending"))
        yield step, state, row, record


def capture_reply(reply, step):
    version = reply.get("model")
    correct_model = isinstance(version, str) and bool(re.fullmatch(re.escape(MODEL) + r"(?:-20\d{2}-\d{2}-\d{2})?", version))
    usage = reply.get("usage")
    if not correct_model or not isinstance(usage, dict):
        return None, None, "unexpected-model-or-missing-usage"
    incoming = usage.get("input_tokens")
    outgoing = usage.get("output_tokens")
    details = usage.get("input_tokens_details") or {}
    emitted = usage.get("output_tokens_details") or {}
    if not isinstance(details, dict) or not isinstance(emitted, dict):
        return None, None, "unexpected-usage"
    read, write, reasoning = details.get("cached_tokens", 0), details.get("cache_write_tokens", 0), emitted.get("reasoning_tokens", 0)
    if any(type(n) is not int or n < 0 for n in (incoming, outgoing, read, write, reasoning)):
        return None, None, "unexpected-usage"
    if read + write > incoming or reasoning > outgoing:
        return None, None, "unexpected-usage"
    usage = {"input_tokens": incoming, "output_tokens": outgoing,
             "input_tokens_details": {"cached_tokens": read, "cache_write_tokens": write},
             "output_tokens_details": {"reasoning_tokens": reasoning}}
    if reply.get("status") != "completed":
        return None, usage, "model-incomplete"
    try:
        blocks = [piece for message in reply["output"] if message["type"] == "message"
                  for piece in message["content"]]
        if any(piece["type"] == "refusal" for piece in blocks):
            return None, usage, "model-refusal"
        decoded = json.loads("".join(piece["text"] for piece in blocks if piece["type"] == "output_text"))
    except (KeyError, TypeError, ValueError):
        return None, usage, "unexpected-response"
    required = ("source",) if step.role == "maintain" else AUDIT_FIELDS
    if not isinstance(decoded, dict) or set(decoded) != set(required):
        return None, usage, "unexpected-response"
    if any(not isinstance(value, str) or not value.strip() for value in decoded.values()):
        return None, usage, "unexpected-response"
    if len(pilot.encode(decoded)) > MAX_REQUEST_BYTES:
        return None, usage, "oversize-response"
    return (decoded if step.role == "maintain" else {"audit": decoded}), usage, None


def run_step(fixture, step, out, purse, key, transport):
    work_manifest(out, fixture)
    entries = list(status(stage_rows(purse.open), out, fixture))
    selected = next(entry for entry in entries if entry[0] == step)
    if selected[1] == "completed":
        print(f"{step.label}: completed earlier; no request sent")
        return
    blocked = [old.label for old, state, _, _ in entries if state not in ("completed", "pending")]
    if blocked:
        raise ValueError(f"A step stopped or has an unsettled reservation ({blocked[0]}). Pack the available results.")
    next_step = next(old for old, state, _, _ in entries if state == "pending")
    if step != next_step:
        raise ValueError(f"Next step in the fixed order: {next_step.command()}")
    candidate = None
    if step.role == "audit":
        prior = load_result(out, Step(step.level, "maintain", step.arm), fixture)
        candidate = prior["result"]["source"]
    data = fixture.request(step, candidate)
    reserved = reserve(data)
    account = purse.begin(step.label, reserved, 1)
    result = usage = reply = None
    reason = None
    started = time.monotonic()
    try:
        reply = transport(data, key)
    except urllib.error.HTTPError as exc:
        reason = f"http-{exc.code}"
        if exc.code < 500 and exc.code != 408:
            usage = {"input_tokens": 0, "output_tokens": 0}
    except (OSError, ValueError):
        reason = "reply-unconfirmed"
    finally:
        wall_seconds = round(time.monotonic() - started, 3)
    if reason is None:
        if isinstance(reply, dict):
            result, usage, reason = capture_reply(reply, step)
        else:
            reason = "unexpected-response"
    amount = wallet.cost(MODEL, usage) if usage is not None else None
    row = {"fixture_sha256": fixture.fingerprint, "step": step.label, "model": MODEL,
           "ledger_id": account["id"], "state": "completed" if result is not None else "stopped",
           "stop_reason": reason, "reserved_usd": reserved, "usd": amount,
           "usage": usage, "transport_wall_seconds": wall_seconds, "result": result}
    pilot.save(result_path(out, step), row)
    if usage is not None:
        purse.end(account, "返事あり", amount, usage)
    # The ledger still contains its maximum reservation if usage could not be confirmed.
    if result is None:
        raise ValueError(f"{step.label}: stopped ({reason}); pack the available results.")
    print(f"{step.label}: completed, USD {amount:.8f}")


def charged(rows, stage=None):
    return round(math.fsum(row["usd"] for row in rows.values() if stage is None or row["stage"] == stage), 8)


def plan(fixture, entries):
    print(f"{MODEL} medium; 12 requests, {OUTPUT_TOKENS} output tokens each")
    print(f"Run cap USD {CAP:.2f}; combined cap USD {wallet.TOTAL:g}; deadline {wallet.LAST.isoformat()}")
    print(f"Fixture SHA-256: {fixture.fingerprint}")
    example = []
    for step in STEPS:
        candidate = fixture.baselines[step.level, step.arm] if step.role == "audit" else None
        example.append((step, reserve(fixture.request(step, candidate))))
    for level in (1, 2, 3):
        print(f"Level {level} baseline-sized request reservations: USD {sum(v for s,v in example if s.level==level):.4f}")
    sample = sum(v for _,v in example)
    print(f"Twelve baseline-sized reservation examples: USD {sample:.4f}; audit candidates are checked individually.")
    if sample > CAP:
        print("The example reservations sum above the run cap. Earlier settled charges release unused reservation.")
    print(f"Ledger combined USD {charged(entries):.6f}; this run USD {charged(entries, STAGE):.6f}")
    print("Fixed presentation order (no requests sent):")
    for step in STEPS:
        print(step.command())


def report_data(fixture, out, entries):
    rows = stage_rows(entries)
    records = []
    for step, state, saved, ledger in status(rows, out, fixture):
        records.append({"level": step.level, "role": step.role, "arm": step.arm, "state": state,
                        "confirmed_usd": saved.get("usd") if saved else None,
                        "ledger_usd": ledger["usd"] if ledger else None,
                        "transport_wall_seconds": saved.get("transport_wall_seconds") if saved else None,
                        "stop_reason": saved.get("stop_reason") if saved else None})
    return {"protocol": PROTOCOL, "fixture_sha256": fixture.fingerprint, "planned": len(STEPS),
            "completed": sum(row["state"] == "completed" for row in records),
            "confirmed_usd": round(math.fsum(row["confirmed_usd"] or 0 for row in records), 8),
            "ledger_usd": charged(entries, STAGE), "steps": records}


def pack(fixture, out, entries, archive):
    secure_directory(out)
    summary = report_data(fixture, out, entries)
    package = {"manifest.json": regular(out / "manifest.json")}
    for step in STEPS:
        if load_result(out, step, fixture) is not None:
            path = result_path(out, step)
            package[path.name] = regular(path)
    if len(package) == 1 and not any(step["ledger_usd"] is not None for step in summary["steps"]):
        raise ValueError("There are no results or reserved steps to return.")
    summary["payload_sha256"] = {name: hashlib.sha256(data).hexdigest() for name, data in package.items()}
    package["report.json"] = pilot.encode(summary) + b"\n"
    with tempfile.NamedTemporaryFile(dir=archive.parent, prefix=".difficulty-", mode="w+b") as temporary:
        with tarfile.open(fileobj=temporary, mode="w:gz") as tar:
            for name, data in sorted(package.items()):
                member = tarfile.TarInfo(name)
                member.size = len(data)
                member.mode = 0o600
                tar.addfile(member, io.BytesIO(data))
        temporary.flush()
        os.fsync(temporary.fileno())
        os.link(temporary.name, archive)
    print(f"Private archive ready: {archive.name}")


def load_ledger(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError("Use the existing non-symlink shared ledger.")
    return wallet.read(path)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("plan", "self-test", "report", "pack", "step"))
    p.add_argument("level", type=int, choices=(1, 2, 3), nargs="?")
    p.add_argument("role", choices=("maintain", "audit"), nargs="?")
    p.add_argument("arm", choices=("c", "pank"), nargs="?")
    p.add_argument("--ledger", type=Path, default=Path.home() / "pank-ledger.jsonl")
    p.add_argument("--out", type=Path, default=Path.home() / "pank-v27-difficulty-private")
    p.add_argument("--archive", type=Path, default=Path.home() / "pank-v27-difficulty.tar.gz")
    args = p.parse_args()
    if args.command == "self-test":
        import owner_self_test
        return owner_self_test.main()
    if args.command == "step" and None in (args.level, args.role, args.arm):
        p.error("step requires level, role and arm")
    if args.command != "step" and any(value is not None for value in (args.level, args.role, args.arm)):
        p.error("only step takes level, role and arm")
    os.umask(0o077)
    try:
        fixture = Fixture(HERE)
        entries = load_ledger(args.ledger)
        if args.command == "plan":
            return plan(fixture, entries)
        if args.command == "report":
            print(json.dumps(report_data(fixture, args.out, entries), indent=2))
            return
        if args.command == "pack":
            return pack(fixture, args.out, entries, args.archive)
        if not {"D-Terra", "D-Terra-C", "V27-Owner-Buffer"} <= {row["stage"] for row in entries.values()}:
            raise ValueError("Use the shared ledger containing the Terra pairs and the earlier owner-buffer run.")
        key = os.environ.get(pilot.KEY, "").strip()
        if not key:
            raise ValueError("Owner key is missing.")
        purse = wallet.Wallet(STAGE, MODEL, args.ledger, caps={STAGE: CAP})
        try:
            return run_step(fixture, Step(args.level, args.role, args.arm), args.out, purse, key, pilot.production_transport)
        finally:
            purse.guard.close()
    except KeyboardInterrupt:
        raise SystemExit("Interrupted. Reservations were retained; use report and pack.") from None
    except FileExistsError:
        raise SystemExit("That archive already exists. Keep it and use a fresh --archive path for a later snapshot.") from None
    except (FileNotFoundError, PermissionError):
        raise SystemExit("A fixed input, the ledger or a private destination is missing or inaccessible.") from None
    except (ValueError, wallet.Over) as exc:
        raise SystemExit(str(exc)) from None


if __name__ == "__main__":
    sys.modules.setdefault("owner", sys.modules[__name__])
    main()
