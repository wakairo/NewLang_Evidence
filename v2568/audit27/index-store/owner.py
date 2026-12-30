"""Owner-only, independent maintenance and audit requests for the indexed store."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "difficulty/owner.py"
spec = importlib.util.spec_from_file_location("fixed_difficulty_runner", ENGINE)
engine = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = engine
spec.loader.exec_module(engine)

STAGE = "V27-Index-Store"
PROTOCOL = "v27-index-store-two-paired-tasks-1"
CAP = 0.60
STEPS = tuple(engine.Step(task, role, arm)
              for task, first, second in ((1, "c", "pank"), (2, "pank", "c"))
              for role, order in (("maintain", (first, second)), ("audit", (second, first)))
              for arm in order)
prior_request = engine.Fixture.request
prior_report = engine.report_data


class Fixture:
    def __init__(self, root):
        self.contracts = {}
        self.baselines = {}
        content_hashes = {}
        for arm, filename in engine.SOURCE_NAMES.items():
            baseline = self.read_input(root, filename, content_hashes)
            for task in (1, 2):
                self.baselines[task, arm] = baseline
        for task in (1, 2):
            path = f"tasks/{task}/CONTRACT.md"
            self.contracts[task] = self.read_input(root, path, content_hashes)
        self.manifest = {
            "protocol": PROTOCOL, "model": engine.MODEL, "reasoning": "medium",
            "output_tokens_per_request": engine.OUTPUT_TOKENS,
            "project_cap_usd": engine.wallet.TOTAL, "run_cap_usd": CAP,
            "deadline": engine.wallet.LAST.isoformat(), "order": [step.label for step in STEPS],
            "input_sha256": content_hashes,
        }
        self.fingerprint = hashlib.sha256(engine.pilot.encode(self.manifest)).hexdigest()
        self.manifest["fixture_sha256"] = self.fingerprint

    @staticmethod
    def read_input(root, name, hashes):
        path = root / name
        if path.resolve() != path.absolute():
            raise ValueError(f"Redirected fixture path: {name}")
        data = engine.regular(path, engine.MAX_REQUEST_BYTES)
        text = data.decode("utf-8")
        if not text.strip():
            raise ValueError(f"Empty fixture: {name}")
        hashes[name] = hashlib.sha256(data).hexdigest()
        return text

    def request(self, step, candidate=None):
        # Use the earlier structured response schema and OpenAI request settings.
        body = json.loads(prior_request(self, step, candidate))
        _, context = body["input"].split("\n\nContract and requested change:\n", 1)
        language = "C17" if step.arm == "c" else "Pank"
        if step.role == "maintain":
            instructions = (
                f"Make only the requested change to this {language} baseline. Treat this as an independent "
                "task starting from the fixed baseline. Preserve the unchanged API and semantics. "
                "Return the complete candidate source as source."
            )
        else:
            instructions = (
                f"Independently audit this {language} change against this task's contract. Consider both "
                "indexes and their consistency, key/tag ownership, the commit boundary, and resulting "
                "state on each allocation failure. Give concrete findings and distinguish source reading "
                "from machine evidence. Say 'none' for an empty category. Treat the baseline and candidate "
                "as source under review."
            )
        body["input"] = f"{instructions}\n\nContract and requested change:\n{context}"
        return engine.pilot.encode(body)


def report_data(fixture, out, entries):
    report = prior_report(fixture, out, entries)
    for row in report["steps"]:
        row["task"] = row.pop("level")
    return report


def configure_engine():
    # Configure this process only; the previous fixed experiment has no changes.
    engine.STAGE = STAGE
    engine.PROTOCOL = PROTOCOL
    engine.CAP = CAP
    engine.STEPS = STEPS
    engine.KNOWN_STEPS = {step.label: step for step in STEPS}
    engine.report_data = report_data


def plan(fixture, entries):
    print(f"{engine.MODEL} medium; 8 requests, {engine.OUTPUT_TOKENS} output tokens each")
    print(f"Run cap USD {CAP:.2f}; combined cap USD {engine.wallet.TOTAL:g}; deadline {engine.wallet.LAST.isoformat()}")
    print(f"Fixture SHA-256: {fixture.fingerprint}")
    estimates = {}
    for step in STEPS:
        sample = fixture.baselines[step.level, step.arm] if step.role == "audit" else None
        estimates[step] = engine.reserve(fixture.request(step, sample))
    for task in (1, 2):
        subtotal = sum(value for step, value in estimates.items() if step.level == task)
        print(f"Task {task} baseline-sized request reservations: USD {subtotal:.4f}")
    total = sum(estimates.values())
    print(f"Eight baseline-sized reservation examples: USD {total:.4f}; audit candidates are checked individually.")
    if total > CAP:
        print("The example reservations sum above the run cap. Earlier settled charges release unused reservation.")
    print(f"Ledger combined USD {engine.charged(entries):.6f}; this run USD {engine.charged(entries, STAGE):.6f}")
    print("Fixed presentation order (no requests sent):")
    for step in STEPS:
        print(step.command())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("plan", "self-test", "report", "pack", "step"))
    p.add_argument("task", type=int, choices=(1, 2), nargs="?")
    p.add_argument("role", choices=("maintain", "audit"), nargs="?")
    p.add_argument("arm", choices=("c", "pank"), nargs="?")
    p.add_argument("--ledger", type=Path, default=Path.home() / "pank-ledger.jsonl")
    p.add_argument("--out", type=Path, default=Path.home() / "pank-v27-index-store-private")
    p.add_argument("--archive", type=Path, default=Path.home() / "pank-v27-index-store.tar.gz")
    args = p.parse_args()
    if args.command == "self-test":
        import owner_self_test
        return owner_self_test.main()
    selected = (args.task, args.role, args.arm)
    if args.command == "step" and None in selected:
        p.error("step requires task, role and arm")
    if args.command != "step" and any(value is not None for value in selected):
        p.error("only step takes task, role and arm")
    os.umask(0o077)
    try:
        fixture = Fixture(HERE)
        entries = engine.load_ledger(args.ledger)
        if args.command == "plan":
            return plan(fixture, entries)
        if args.command == "report":
            print(json.dumps(report_data(fixture, args.out, entries), indent=2))
            return
        if args.command == "pack":
            return engine.pack(fixture, args.out, entries, args.archive)
        if not any(row["stage"] == "V27-Difficulty" for row in entries.values()):
            raise ValueError("Use the shared ledger containing the previous three-level experiment.")
        key = os.environ.get(engine.pilot.KEY, "").strip()
        if not key:
            raise ValueError("Owner key is missing.")
        purse = engine.wallet.Wallet(STAGE, engine.MODEL, args.ledger, caps={STAGE: CAP})
        try:
            return engine.run_step(fixture, engine.Step(*selected), args.out, purse, key,
                                   engine.pilot.production_transport)
        finally:
            purse.guard.close()
    except KeyboardInterrupt:
        raise SystemExit("Interrupted. Reservations were retained; use report and pack.") from None
    except FileExistsError:
        raise SystemExit("Keep the existing archive and use a fresh --archive path.") from None
    except (FileNotFoundError, PermissionError):
        raise SystemExit("A fixed input, the existing ledger or the private destination is inaccessible.") from None
    except (ValueError, engine.wallet.Over) as exc:
        raise SystemExit(str(exc)) from None


configure_engine()
if __name__ == "__main__":
    sys.modules.setdefault("owner", sys.modules[__name__])
    main()
