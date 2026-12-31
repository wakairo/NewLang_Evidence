"""Regression checks for resume and accounting without paid requests or Docker."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch

from pilot import Runner, config_for_mock, fit
from records import PilotError, Wallet, amount, cost, lock
from oracle import suite


class Journal(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.state = Path(self.temp.name)
        self.key = self.state / "wallet"
        self.identity = {"image": {"config": "mock-id"}}
        self.config = config_for_mock()

    def run_for(self, handle):
        return Runner(self.state, self.state, self.identity, self.config,
                      {"seed": 43, "change": "TEST CHANGE 43"}, Wallet(handle), True)

    def test_uncertain_send_is_not_retried(self):
        with lock(self.key) as handle:
            runner = self.run_for(handle)
            with patch("pilot.stub_response", side_effect=PilotError("network interrupted")) as api:
                with self.assertRaisesRegex(PilotError, "network interrupted"):
                    runner.turn(self.state, "c", 1, 1, {"input": "first"}, amount(1))
                api.assert_called_once()
        with lock(self.key) as handle, patch("pilot.stub_response") as api:
            runner = self.run_for(handle)
            with self.assertRaisesRegex(PilotError, "no durable reply"):
                runner.turn(self.state, "c", 1, 1, {"input": "first"}, amount(1))
            api.assert_not_called()

    def test_saved_reply_is_not_charged_twice(self):
        with lock(self.key) as handle:
            runner = self.run_for(handle)
            _, reply, charged = runner.turn(self.state, "c", 1, 1, {}, amount(1))
        with lock(self.key) as handle, patch("pilot.stub_response") as api:
            runner = self.run_for(handle)
            self.assertEqual(runner.turn(self.state, "c", 1, 1, {}, amount(1))[1:],
                             (reply, charged))
            self.assertEqual(len(runner.wallet.rows), 1)
            api.assert_not_called()

    def test_sealed_change_only_appears_in_phase_two(self):
        with lock(self.key) as handle:
            runner = self.run_for(handle)
            self.assertNotIn("TEST CHANGE 43", runner.payload("pank", 1, {}, [], self.state, amount(1), {})["input"])
            self.assertIn("TEST CHANGE 43", runner.payload("pank", 2, {}, [], self.state, amount(1), {})["input"])

    def test_outputs_fit_a_reserved_upper_bound(self):
        self.assertIsNone(fit({"input": "a" * 32768}, self.config, amount("0.01")))
        body, reserved = fit({"input": "short"}, self.config, amount("0.03"))
        self.assertIn(b"max_output_tokens", body)
        self.assertLessEqual(reserved, amount("0.03"))
        usage = {"input_tokens": 1000, "output_tokens": 800,
                 "input_tokens_details": {"cached_tokens": 800}}
        self.assertEqual(cost(usage, self.config["prices"]), amount("0.00424"))

    def test_solver_detection_runs_in_the_same_command_sandbox(self):
        script = Path(__file__).with_name("author-tool.py")
        arguments = [str(script), "30", "why3", "prove", "obligation.mlw"]
        with patch("sys.argv", arguments), patch("shutil.copytree"), redirect_stdout(StringIO()):
            with patch("subprocess.run") as run:
                run.return_value.returncode = 0
                runpy.run_path(str(script), run_name="__main__")
        commands = [call.args[0] for call in run.call_args_list]
        self.assertEqual(commands, [["why3", "config", "detect"],
                                    ["why3", "prove", "obligation.mlw"]])

    def test_unchanged_scoring_denominators(self):
        for phase, total in ((1, 85), (2, 100)):
            public, sealed = suite(phase, 0), suite(phase, 43)
            self.assertEqual(len({case["id"] for case in public}), total)
            self.assertEqual([case["id"] for case in public], [case["id"] for case in sealed])
            self.assertNotEqual(public, sealed)


if __name__ == "__main__":
    main()
