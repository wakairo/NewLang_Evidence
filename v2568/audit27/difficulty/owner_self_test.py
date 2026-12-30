"""Offline coverage of scheduling, accounting and archive boundaries."""
import datetime
import hashlib
import json
from pathlib import Path
import tarfile
import tempfile
from unittest.mock import patch

import owner


def fixture_in(root):
    for level in (1, 2, 3):
        parent = root / "stages" / str(level)
        parent.mkdir(parents=True)
        (parent / "CONTRACT.md").write_text(f"FIXED-CONTRACT-{level}")
        for arm, name in owner.SOURCE_NAMES.items():
            (parent / name).write_text(f"FIXED-BASELINE-{level}-{arm}")
    return owner.Fixture(root)


def refuse_network(*unused):
    raise AssertionError("Self-test attempted to use a live transport.")


def reply(step, data, key):
    body = json.loads(data)
    assert not key and body["store"] is False
    assert body["model"] == owner.MODEL and body["max_output_tokens"] == owner.OUTPUT_TOKENS
    assert "previous_response_id" not in body and "tools" not in body
    assert f"FIXED-CONTRACT-{step.level}" in body["input"]
    assert f"FIXED-BASELINE-{step.level}-{step.arm}" in body["input"]
    source = f"MATCHING-CANDIDATE-{step.level}-{step.arm}"
    if step.role == "maintain":
        assert "Candidate:" not in body["input"]
        output = {"source": source}
    else:
        assert body["input"].count("MATCHING-CANDIDATE-") == 1 and source in body["input"]
        output = {field: f"FAKE-AUDIT-{field}" for field in owner.AUDIT_FIELDS}
    return {"model": owner.MODEL, "status": "completed", "usage": {"input_tokens": 5, "output_tokens": 10},
            "output": [{"type": "message", "content": [{"type": "output_text", "text": json.dumps(output)}]}]}


def fails(kind, fn, *args):
    try:
        fn(*args)
    except kind:
        return
    raise AssertionError(f"Expected {kind.__name__}")


def fully_run(root, fixture):
    purse = owner.wallet.Wallet(owner.STAGE, owner.MODEL, root / "ledger", caps={owner.STAGE: owner.CAP})
    out = root / "private"
    archive = root / "return.tar.gz"
    try:
        fails(ValueError, owner.run_step, fixture, owner.STEPS[1], out, purse, "", refuse_network)
        assert not purse.open
        for step in owner.STEPS:
            def fake(data, key):
                return reply(step, data, key)
            owner.run_step(fixture, step, out, purse, "", fake)
        owner.run_step(fixture, owner.STEPS[0], out, purse, "", refuse_network)
        data = owner.report_data(fixture, out, purse.open)
        assert data["completed"] == len(purse.open) == 12
        assert abs(data["confirmed_usd"] - 12 * 0.000055) < 1e-12
        assert data["ledger_usd"] == data["confirmed_usd"]
        assert all(isinstance(row["transport_wall_seconds"], float) and row["transport_wall_seconds"] >= 0
                   for row in data["steps"])
        assert "MATCHING-CANDIDATE" not in json.dumps(data)
        (out / "unrelated.txt").write_text("UNRELATED-PRIVATE-DATA")
        (out / "stray.json").symlink_to(out / "unrelated.txt")
        owner.pack(fixture, out, purse.open, archive)
        with tarfile.open(archive) as tar:
            assert {m.name for m in tar.getmembers()} == {
                "manifest.json", "report.json", *(f"{step.label}.json" for step in owner.STEPS),
            }
            assert all(m.isfile() and m.mode == 0o600 for m in tar.getmembers())
            report_bytes = tar.extractfile("report.json").read()
            assert b"UNRELATED-PRIVATE-DATA" not in report_bytes
            report = json.loads(report_bytes)
            assert len(report["payload_sha256"]) == 13
            for name, digest in report["payload_sha256"].items():
                assert hashlib.sha256(tar.extractfile(name).read()).hexdigest() == digest
        saved = archive.read_bytes()
        fails(FileExistsError, owner.pack, fixture, out, purse.open, archive)
        assert archive.read_bytes() == saved
        fixture_in(root / "other-fixture")
        replacement = root / "other-fixture/stages/3/base.nl"
        replacement.write_text("Changed in the other fixture")
        other = owner.Fixture(root / "other-fixture")
        assert other.fingerprint != fixture.fingerprint
        fails(ValueError, owner.run_step, other, owner.STEPS[0], out, purse, "", refuse_network)
        allowed = owner.result_path(out, owner.STEPS[0])
        allowed.unlink()
        allowed.symlink_to(out / "unrelated.txt")
        fails(ValueError, owner.pack, fixture, out, purse.open, root / "second.tar.gz")
    finally:
        purse.guard.close()


def interrupted(root, fixture, effect, expected_state):
    purse = owner.wallet.Wallet(owner.STAGE, owner.MODEL, root / "ledger", caps={owner.STAGE: owner.CAP})
    out = root / "private"
    try:
        def transport(data, key):
            raise effect
        fails(KeyboardInterrupt if isinstance(effect, KeyboardInterrupt) else ValueError,
              owner.run_step, fixture, owner.STEPS[0], out, purse, "", transport)
        assert len(purse.open) == 1 and next(iter(purse.open.values()))["state"] == "返事待ち"
        before = list(purse.open)
        fails(ValueError, owner.run_step, fixture, owner.STEPS[0], out, purse, "", refuse_network)
        assert list(purse.open) == before
        report = owner.report_data(fixture, out, purse.open)
        assert report["steps"][0]["state"] == expected_state and report["ledger_usd"] > 0
        owner.pack(fixture, out, purse.open, root / "partial.tar.gz")
    finally:
        purse.guard.close()


def guard_test(root, fixture, cap, total):
    purse = owner.wallet.Wallet(owner.STAGE, owner.MODEL, root / "ledger", caps={owner.STAGE: cap}, total=total)
    try:
        fails(owner.wallet.Over, owner.run_step, fixture, owner.STEPS[0], root / "private", purse, "", refuse_network)
        assert not purse.open
    finally:
        purse.guard.close()


def main():
    with tempfile.TemporaryDirectory() as path, patch.object(owner.pilot, "production_transport", refuse_network):
        root = Path(path)
        future = datetime.datetime(2099, 1, 1, tzinfo=datetime.timezone.utc)
        with patch.object(owner.wallet, "LAST", future):
            return exercises(root)


def exercises(root):
    fixture = fixture_in(root / "fixture")
    for directory in ("full", "interrupt", "timeout", "run-budget", "overall-budget", "expiry"):
        (root / directory).mkdir()
    fully_run(root / "full", fixture)
    interrupted(root / "interrupt", fixture, KeyboardInterrupt(), "ledger-pending")
    interrupted(root / "timeout", fixture, TimeoutError(), "saved-ledger-pending")
    guard_test(root / "run-budget", fixture, 0.00001, owner.wallet.TOTAL)
    guard_test(root / "overall-budget", fixture, owner.CAP, 0.00001)
    expired = datetime.datetime(2000, 1, 1, tzinfo=datetime.timezone.utc)
    with patch.object(owner.wallet, "LAST", expired):
        guard_test(root / "expiry", fixture, owner.CAP, owner.wallet.TOTAL)
    print("Dry run passed: 12 fake requests, isolated audits, stops and private archive. Chargeable API calls: 0.")


if __name__ == "__main__":
    main()
