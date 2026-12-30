"""Exercise the eight-step index fixture with a fake transport and fresh ledger."""
import datetime
import hashlib
import json
from pathlib import Path
import tarfile
import tempfile
from unittest.mock import patch

import owner


def fixture_at(root):
    root.mkdir()
    for arm, filename in owner.engine.SOURCE_NAMES.items():
        (root / filename).write_text(f"SHARED-BASELINE-{arm}")
    for task in (1, 2):
        folder = root / "tasks" / str(task)
        folder.mkdir(parents=True)
        (folder / "CONTRACT.md").write_text(f"EXCLUSIVE-CONTRACT-{task}")
    return owner.Fixture(root)


def no_request(*unused):
    raise AssertionError("Dry run attempted a real or unexpected request.")


def reject(kind, fn, *args):
    try:
        fn(*args)
    except kind:
        return
    raise AssertionError(f"Expected {kind.__name__}.")


def fake_reply(step, data, key):
    body = json.loads(data)
    assert not key and body["store"] is False and body["model"] == owner.engine.MODEL
    assert body["max_output_tokens"] == owner.engine.OUTPUT_TOKENS
    assert "previous_response_id" not in body and "tools" not in body
    assert f"EXCLUSIVE-CONTRACT-{step.level}" in body["input"]
    assert f"EXCLUSIVE-CONTRACT-{3-step.level}" not in body["input"]
    assert f"SHARED-BASELINE-{step.arm}" in body["input"]
    assert body["input"].count("SHARED-BASELINE-") == 1
    candidate = f"PRIVATE-CANDIDATE-{step.level}-{step.arm}"
    if step.role == "maintain":
        assert "Candidate:" not in body["input"]
        result = {"source": candidate}
    else:
        assert body["input"].count("PRIVATE-CANDIDATE-") == 1 and candidate in body["input"]
        assert tuple(body["text"]["format"]["schema"]["required"]) == owner.engine.AUDIT_FIELDS
        result = {field: "private mock audit" for field in owner.engine.AUDIT_FIELDS}
    return {"model": owner.engine.MODEL, "status": "completed",
            "usage": {"input_tokens": 13, "output_tokens": 20},
            "output": [{"type": "message", "content": [{"type": "output_text", "text": json.dumps(result)}]}]}


def wallet_at(path, cap=owner.CAP):
    return owner.engine.wallet.Wallet(owner.STAGE, owner.engine.MODEL, path, caps={owner.STAGE: cap})


def complete_run(root, fixture):
    engine = owner.engine
    purse = wallet_at(root / "ledger")
    out = root / "results"
    try:
        reject(ValueError, engine.run_step, fixture, owner.STEPS[1], out, purse, "", no_request)
        assert not purse.open
        for step in owner.STEPS:
            def transport(data, key):
                return fake_reply(step, data, key)
            engine.run_step(fixture, step, out, purse, "", transport)
        engine.run_step(fixture, owner.STEPS[0], out, purse, "", no_request)
        report = owner.report_data(fixture, out, purse.open)
        assert report["completed"] == report["planned"] == len(purse.open) == 8
        assert abs(report["confirmed_usd"] - 8 * 0.000113) < 1e-12
        assert all(row["task"] in (1, 2) and row["transport_wall_seconds"] >= 0 for row in report["steps"])
        assert "PRIVATE-CANDIDATE" not in json.dumps(report)
        (out / "ignored-contents.txt").write_text("Not part of the return")
        (out / "ignored-link").symlink_to(out / "ignored-contents.txt")
        archive = root / "result.tar.gz"
        engine.pack(fixture, out, purse.open, archive)
        expected = {"manifest.json", "report.json", *(f"{step.label}.json" for step in owner.STEPS)}
        with tarfile.open(archive) as tar:
            assert set(tar.getnames()) == expected
            assert all(m.isfile() and m.mode == 0o600 for m in tar.getmembers())
            packed = json.load(tar.extractfile("report.json"))
            assert set(packed["payload_sha256"]) == expected - {"report.json"}
            for name, digest in packed["payload_sha256"].items():
                assert hashlib.sha256(tar.extractfile(name).read()).hexdigest() == digest
        unchanged = archive.read_bytes()
        reject(FileExistsError, engine.pack, fixture, out, purse.open, archive)
        assert archive.read_bytes() == unchanged
    finally:
        purse.guard.close()


def interrupted_run(root, fixture):
    engine = owner.engine
    purse = wallet_at(root / "ledger")
    out = root / "results"
    def unknown_reply(*unused):
        raise TimeoutError()
    try:
        reject(ValueError, engine.run_step, fixture, owner.STEPS[0], out, purse, "", unknown_reply)
        reject(ValueError, engine.run_step, fixture, owner.STEPS[0], out, purse, "", no_request)
        report = owner.report_data(fixture, out, purse.open)
        assert report["steps"][0]["state"] == "saved-ledger-pending"
        assert len(purse.open) == 1 and report["ledger_usd"] > 0 and report["confirmed_usd"] == 0
        engine.pack(fixture, out, purse.open, root / "partial.tar.gz")
    finally:
        purse.guard.close()


def budget_guard(root, fixture, cap):
    engine = owner.engine
    purse = wallet_at(root / "ledger", cap)
    try:
        reject(engine.wallet.Over, engine.run_step, fixture, owner.STEPS[0],
               root / "results", purse, "", no_request)
        assert not purse.open
    finally:
        purse.guard.close()


def main():
    future = datetime.datetime(2099, 1, 1, tzinfo=datetime.timezone.utc)
    past = datetime.datetime(2000, 1, 1, tzinfo=datetime.timezone.utc)
    with tempfile.TemporaryDirectory() as path, patch.object(owner.engine.pilot, "production_transport", no_request):
        root = Path(path)
        for name in ("complete", "timeout", "cap", "expiry"):
            (root / name).mkdir()
        with patch.object(owner.engine.wallet, "LAST", future):
            fixture = fixture_at(root / "fixture")
            assert len(fixture.manifest["input_sha256"]) == 4
            complete_run(root / "complete", fixture)
            interrupted_run(root / "timeout", fixture)
            budget_guard(root / "cap", fixture, 0.00001)
        with patch.object(owner.engine.wallet, "LAST", past):
            budget_guard(root / "expiry", fixture, owner.CAP)
    print("Dry run passed: eight fake requests, independent tasks and audits, stops and private archive. Chargeable API calls: 0.")


if __name__ == "__main__":
    main()
