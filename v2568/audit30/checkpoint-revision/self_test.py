"""Exercise the owner schedule with local responses and trusted synthetic feedback."""
from datetime import datetime, timezone
from pathlib import Path
import json
from tempfile import TemporaryDirectory
from unittest.mock import patch

import owner as study

engine = study.engine
wallet = study.wallet


def expect_error(function, *args, contains=None):
    try:
        function(*args)
    except (ValueError, wallet.Over) as error:
        if contains is not None:
            assert contains in str(error), str(error)
        return
    raise AssertionError("Expected the request to be rejected.")


def response(script):
    return {
        "status": "completed",
        "model": study.MODEL,
        "usage": {"input_tokens": 150, "output_tokens": 100},
        "output": [{"type": "message", "content": [
            {"type": "output_text", "text": json.dumps({"source": script})}
        ]}],
    }


def replace_once(source, line):
    anchor = next(part for part in source.splitlines() if part.strip() and source.count(part) == 1)
    return f"<<<<<<< SEARCH\n{anchor}\n=======\n{anchor}\n// {line}\n>>>>>>> REPLACE\n"


def fake_grade(passed):
    def grade(arm, source):
        assert arm in ("c", "pank") and source.strip()
        counts = study.PUBLIC_PASS_COUNTS if passed else {}
        return {"passed": passed, "phase": "public" if passed else "strict-c17-build", "counts": counts,
                "text": "Passed" if passed else "EXAMPLE-COMPILER: known public error"}
    return grade


def fake_review(fixture, step, grade, unresolved=False):
    checks = {name: {"status": "verified", "basis": "source", "lines": [[1, 1]],
                     "reason": "Synthetic evidence for the runner test."}
              for name in study.assurance.OBLIGATIONS}
    if unresolved:
        checks["rollback"]["status"] = "unknown"
        checks["rollback"]["reason"] = "EXAMPLE-REVIEW: the failure path still needs evidence."
    return {"fixture_sha256": fixture.fingerprint, "step": step.label,
            "candidate_sha256": grade["candidate_sha256"], "reviewer": "synthetic reviewer",
            "review_seconds": 1.0, "obligations": checks}


def run_schedule(root, fixture):
    out = root / "result"
    purse = wallet.Wallet(study.STAGE, study.MODEL, root / "ledger", caps={study.STAGE:study.CAP})
    replies = []
    c1, p1 = study.STEPS[:2]
    try:
        def fake(step):
            def call(raw, key):
                assert not key
                request = json.loads(raw)
                assert request["model"] == study.MODEL and request["reasoning"] == {"effort":"medium"}
                assert request["max_output_tokens"] == 12_288 and request["store"] is False
                assert "tools" not in request and "previous_response_id" not in request
                assert "HOLDOUT-SENTINEL" not in request["input"]
                assert fixture.contract in request["input"]
                if step.level == 2 and step.arm == "c":
                    assert "previous replacement did not apply" in request["input"]
                    assert fixture.baselines["c"] in request["input"]
                if step.level == 3 and step.arm == "c":
                    assert "EXAMPLE-REVIEW: the failure path still needs evidence" in request["input"]
                if step.level > 1 and step.arm == "pank":
                    assert "EXAMPLE-COMPILER: known public error" in request["input"]
                    assert f"revision {step.level - 1}" in request["input"]
                    assert "// candidate-pank-1" in request["input"]
                replies.append(step.label)
                return response("malformed block" if step == c1 else
                                replace_once(fixture.prompt_source, f"candidate-{step.arm}-{step.level}"))
            return call

        expect_error(study.send, fixture, p1, out, purse, "", fake(p1), contains=study.command(c1))
        study.send(fixture, c1, out, purse, "", fake(c1))
        study.send(fixture, p1, out, purse, "", fake(p1))
        study.send(fixture, c1, out, purse, "", fake(c1))
        p2 = engine.Step(2,"maintain","pank")
        expect_error(study.send, fixture, p2, out, purse, "", fake(p2), contains="feedback is pending")
        c_grade = study.create_feedback(fixture, out, c1, fake_grade(False))
        assert c_grade["result"] == "edit-unapplied" and c_grade["candidate_sha256"] is None
        bad_grade = {**c_grade, "partition":"holdout"}
        expect_error(study.save_feedback, fixture, out, c1, bad_grade, contains="public")
        study.save_feedback(fixture, out, c1, c_grade)
        study.save_feedback(fixture, out, p1, study.create_feedback(fixture, out, p1, fake_grade(False)))
        for level in range(2, 7):
            steps = [step for step in study.STEPS if step.level == level and (level <= 3 or step.arm == "pank")]
            for step in steps:
                study.send(fixture, step, out, purse, "", fake(step))
            for step in steps:
                grade = study.create_feedback(fixture, out, step, fake_grade(step.arm == "c"))
                study.save_feedback(fixture, out, step, grade)
            if level <= 3:
                c_step = engine.Step(level, "maintain", "c")
                action = study.next_action(fixture, out, purse.open)
                assert action.step is None and action.missing_review == (c_step,)
                c_grade = study.grade_record(fixture, out, c_step)
                receipt = fake_review(fixture, c_step, c_grade, unresolved=level == 2)
                expect_error(study.save_review, fixture, out, c_step,
                             {**receipt, "candidate_sha256": "0" * 64}, contains="candidate")
                incomplete = {**receipt, "obligations": {}}
                expect_error(study.save_review, fixture, out, c_step, incomplete, contains="every common obligation")
                study.save_review(fixture, out, c_step, receipt)
        assert len(replies)==9
        report = study.report_data(fixture, out, purse.open)
        assert report["terminal"] == {
            "c":{"round":3, "state":"public-and-review-verified"},
            "pank":{"round":6, "state":"attempt-limit"},
        }
        assert report["completed"] == 9 and len(report["request_provenance"]) == 9
        assert report["request_provenance"]["3-maintain-c"]["source_review_sha256"]
        assert len(report["source_reviews"]) == 2
        destination = root / "private.tar.gz"
        engine.pack(fixture, out, purse.open, destination)
        with study.archive_state(fixture, destination) as extracted:
            c3 = engine.Step(3, "maintain", "c")
            p6 = engine.Step(6, "maintain", "pank")
            study.materialize(fixture, extracted, c3, root / "final.c")
            study.materialize(fixture, extracted, p6, root / "final.nl")
            assert "// candidate-c-3" in (root / "final.c").read_text()
            assert "// candidate-pank-1" in (root / "final.nl").read_text()
            assert "// candidate-pank-6" in (root / "final.nl").read_text()
    finally:
        purse.guard.close()
    return len(replies)


def test_unknown_and_deadline(root, fixture):
    def timeout(*args):
        raise TimeoutError()

    c1, p1 = study.STEPS[:2]
    purse = wallet.Wallet(study.STAGE,study.MODEL,root / "unknown-ledger",caps={study.STAGE:study.CAP})
    try:
        expect_error(study.send, fixture, c1, root / "unknown", purse, "", timeout, contains="reply-unconfirmed")
        expect_error(study.send, fixture, p1, root / "unknown", purse, "", timeout, contains="unconfirmed")
        assert len(purse.open)==1 and next(iter(purse.open.values()))["state"]=="返事待ち"
    finally:
        purse.guard.close()
    earlier = datetime(2000, 1, 1, tzinfo=timezone.utc)
    with patch.object(wallet, "LAST", earlier):
        purse = wallet.Wallet(study.STAGE,study.MODEL,root/"expired-ledger",caps={study.STAGE:study.CAP})
        try:
            expect_error(study.send,fixture,c1,root/"expired",purse,"",timeout)
            assert not purse.open
        finally:
            purse.guard.close()


def main():
    fixture = study.Fixture()
    later = datetime(2099, 1, 1, tzinfo=timezone.utc)
    with TemporaryDirectory(prefix="checkpoint-owner-test-") as temp, patch.object(wallet, "LAST", later):
        root=Path(temp)
        count=run_schedule(root, fixture)
        test_unknown_and_deadline(root, fixture)
    print(f"Dry run passed. {count} fake responses, public test and source review revisions, separate stopping, "
          "unapplied edits, archive replay, held reservations and no chargeable API calls.")
