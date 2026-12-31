"""Exercise the owner broker completely without provider calls."""
from contextlib import contextmanager
from decimal import Decimal
import json
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from broker import (ARMS, Broker, BrokerError, GATES, KEY, Wallet, archive, encode, fit_request,
                    isolated_grade, locked_file, stamp, submission_text)

CONFIG = {
    "experiment_id": "cycle31-keyless-mock", "model": "gpt-6.1-terra",
    "expires_at": "2099-01-01T00:00:00+00:00", "phase_usd": ["1", "1"],
    "experiment_usd": "12", "project_usd": "18", "min_output_tokens": 512,
    "max_output_tokens": 4096,
}


def reply(arm, phase, attempt, stop=False, proof_artifacts=None):
    submission = {"source": f"{arm}:{phase}:{attempt}", "claims": [], "stop": stop}
    if proof_artifacts is not None:
        submission["proof_artifacts"] = proof_artifacts
    return {"id": "fake", "status": "completed",
            "usage": {"input_tokens": 10, "output_tokens": 5},
            "output": [{"type": "message", "content": [{"type": "output_text",
                        "text": encode(submission).decode()}]}]}


class BrokerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        folder = Path(self.temp.name)
        self.state, self.root = folder / "state", folder / "fixture"
        self.root.mkdir()
        self.output = folder / "result.tar.gz"
        self.seal = folder / "seal"
        self.seal.write_text("sealed-check!")
        for name in ("grade.py", "native.c", "proof-harness.c", "cases.py", "Dockerfile"):
            (self.root / name).write_text("\n")
        (self.root / "REQUIREMENTS.md").write_text(
            "common requirements\n## 第2段階の変更\nsecret phase two\n## 事前固定する保証要求\ngates")
        self.requests, self.grades, self.keys = [], [], set()
        self.fault_sender = False
        self.fault_grader = False

    @contextmanager
    def controller(self, config=None, wallet_type=Wallet):
        with locked_file(self.state / "broker.lock"), locked_file(self.state / "mock-wallet.jsonl") as journal:
            yield Broker(self.state, self.root, config or CONFIG, "image", self.seal,
                         {"pank": "pank documentation"}, wallet_type(journal), self.send, self.grade)

    def send(self, body, key, arm, phase, attempt):
        self.assertNotIn(key, self.keys)
        self.keys.add(key)
        data = json.loads(body)
        self.assertNotIn("sealed-check!", data["input"])
        self.assertEqual(phase == 2, "secret phase two" in data["input"])
        self.assertEqual(arm == "pank", "pank documentation" in data["input"])
        self.requests.append((arm, phase, attempt, data))
        if self.fault_sender:
            raise BrokerError("Unconfirmed test transport")
        proof = None if attempt == 1 else [{"name": "Check.lean", "text": f"-- witness {arm}:{phase}:{attempt}\n"}]
        return reply(arm, phase, attempt, stop=arm == "c" and phase == 2 and attempt == 2,
                     proof_artifacts=proof)

    def grade(self, arm, phase, candidate, result_dir, seal):
        if self.fault_grader:
            raise BrokerError("Unconfirmed test grading infrastructure")
        if seal is not None:
            self.assertEqual(seal, self.seal)
            self.assertEqual(len(self.requests), 33)
            self.assertEqual(len(list((self.state / "phases").rglob("stop.json"))), 12)
        self.grades.append((arm, phase, candidate, seal))
        attempt = int(candidate.read_text().split(":")[-1])
        return dict(zip(GATES, (True, attempt >= 2, attempt >= 3, attempt >= 3)))

    def test_complete_resume_freeze_and_pack(self):
        with self.controller() as broker:
            report = broker.finish()
            archive(self.state, self.output)
        self.assertEqual(report["stage_count"], 12)
        self.assertEqual(report["confirmed_usd"], "0.001155")
        self.assertEqual(len(self.requests), 33)
        self.assertEqual(len(report["sealed"]), 33)
        for phase in report["phases"]:
            wanted = "author-stop" if phase["arm"] == "c" and phase["phase"] == 2 else "public-full"
            self.assertEqual(phase["reason"], wanted)
        with tarfile.open(self.output) as tar:
            names = tar.getnames()
            self.assertIn("report.json", names)
            self.assertNotIn("mock-wallet.jsonl", names)
            self.assertNotIn("seal", names)
            source = report["phases"][0]["checkpoints"]["public"]["source"]
            home = Path(source).parent
            attached = (home / "proof-artifacts" / "Check.lean").as_posix()
            index = json.load(tar.extractfile((home / "proof-artifacts.json").as_posix()))
            self.assertEqual(index["candidate_sha256"], stamp(tar.extractfile(source).read()))
            self.assertEqual(index["files"]["Check.lean"]["sha256"], stamp(tar.extractfile(attached).read()))
        before = len(self.grades), len(self.requests)
        with self.controller() as broker:
            self.assertEqual(report, broker.finish())
        self.assertEqual(before, (len(self.grades), len(self.requests)))

    def test_pending_never_resends(self):
        self.fault_sender = True
        with self.controller() as broker, self.assertRaisesRegex(BrokerError, "Unconfirmed test"):
            broker.finish()
        self.fault_sender = False
        with self.controller() as broker, self.assertRaisesRegex(BrokerError, "Do not resend"):
            broker.finish()
        self.assertEqual(len(self.requests), 1)

    def test_saved_reply_settlement_and_grading_resume(self):
        class InterruptedWallet(Wallet):
            def settle(self, row, reply):
                raise BrokerError("Interrupted after saving provider reply")

        with self.controller(wallet_type=InterruptedWallet) as broker, self.assertRaisesRegex(BrokerError, "saving"):
            broker.finish()
        self.assertEqual(len(self.requests), 1)
        self.fault_grader = True
        with self.controller() as broker, self.assertRaisesRegex(BrokerError, "grading"):
            broker.finish()
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(len(self.grades), 0)
        self.fault_grader = False
        with self.controller() as broker:
            report = broker.finish()
        self.assertEqual(report["stage_count"], 12)
        self.assertEqual(len(self.requests), 33)

    def test_budget_and_expiry_do_not_send(self):
        with self.controller(CONFIG | {"phase_usd": ["0.000001"] * 2}) as broker:
            report = broker.finish()
        self.assertEqual({phase["reason"] for phase in report["phases"]}, {"budget"})
        self.assertEqual(self.requests, [])

    def test_expiry(self):
        with self.controller(CONFIG | {"expires_at": "2020-01-01T00:00:00+00:00"}) as broker:
            report = broker.finish()
        self.assertEqual({phase["reason"] for phase in report["phases"]}, {"deadline"})
        self.assertEqual(self.requests, [])

    def test_budget_matches_legacy_money(self):
        payload = {"model": "gpt-6.1-terra", "max_output_tokens": 4096}
        self.assertIsNone(fit_request(payload, Decimal("0.001"), 512, 4096))
        framed, amount = fit_request(payload, Decimal("0.00778"), 512, 4096)
        self.assertGreaterEqual(json.loads(framed)["max_output_tokens"], 512)
        self.assertLessEqual(amount, Decimal("0.00778"))

    def test_real_host_grading_protocol_drops_key_and_accepts_pretty_json(self):
        (self.root / "grade.py").write_text(
            "import os,sys,json,hashlib\nfrom pathlib import Path\n"
            "assert 'PANK_PILOT_OPENAI_KEY' not in os.environ\n"
            "assert 'OPENAI_API_KEY' not in os.environ\n"
            "arm,phase,source,out,_,image=sys.argv[1:]\n"
            "assert arm=='c' and phase=='1' and image=='hash'\n"
            "assert not Path(out).exists()\n"
            "Path(out).mkdir()\n"
            "print(json.dumps(dict(compiled=True, public_pass=True, proof_pass=False, safety_pass=True,"
            " candidate_sha256=hashlib.sha256(Path(source).read_bytes()).hexdigest()), indent=2))\n"
        )
        self.state.mkdir()
        source = self.state / "source.c"
        source.write_text("source")
        with patch.dict(os.environ, {KEY: "fake-sentinel", "OPENAI_API_KEY": "fake-sentinel"}):
            result = isolated_grade(self.root, self.state, "hash", "c", 1,
                                    source, self.state / "grade-out", None)
        self.assertTrue(result["compiled"])
        self.assertFalse(result["proof_pass"])

    def test_invalid_attachment_names_and_sizes_are_refused(self):
        invalid = [
            [{"name": "../Check.lean", "text": "proof"}],
            [{"name": "directory/Check.lean", "text": "proof"}],
            [{"name": "a\\b.lean", "text": "proof"}],
            [{"name": "Check.lean", "text": "a"}, {"name": "check.lean", "text": "b"}],
            [{"name": "Proof.txt", "text": "é" * 16385}],
            [{"name": f"proof-{i}.txt", "text": "x" * 22000} for i in range(3)],
            [{"name": f"proof-{i}.txt", "text": "x"} for i in range(9)],
        ]
        for proof in invalid:
            with self.subTest(artifact=proof[0]["name"], count=len(proof)):
                value, status = submission_text(reply("c", 1, 1, proof_artifacts=proof))
                self.assertIsNone(value)
                self.assertEqual(status, "invalid-submission")
        self.assertIsNotNone(submission_text(reply("pank", 1, 1))[0])
        self.assertIsNotNone(submission_text(reply("pank", 1, 1, proof_artifacts=[]))[0])

    def test_archive_rejects_changed_proof_attachment(self):
        with self.controller() as broker:
            broker.finish()
        proof = next((self.state / "phases").rglob("Check.lean"))
        proof.write_text("altered witness")
        with self.assertRaisesRegex(BrokerError, "proof artifact differs"):
            archive(self.state, self.output)
        self.assertFalse(self.output.exists())

    def test_existing_source_does_not_become_new_candidate(self):
        with self.controller() as broker, self.assertRaisesRegex(BrokerError, "grading"):
            self.fault_grader = True
            broker.finish()
        candidate, = (self.state / "phases").rglob(ARMS["c"])
        candidate.write_text("different source")
        with self.controller() as broker, self.assertRaisesRegex(BrokerError, "differs"):
            broker.finish()
        self.assertEqual(len(self.requests), 1)


if __name__ == "__main__":
    unittest.main()
