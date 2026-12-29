"""Exercise the Terra C entry point with local fixtures and no paid transport."""
import datetime
import hashlib
import json
import pathlib
import tempfile
import zipfile
from unittest.mock import patch

from test_terra import invoke
import run


def main():
    with tempfile.TemporaryDirectory() as temporary:
        root = pathlib.Path(temporary)
        cards = root / "cards"
        cards.mkdir()
        names = "q1 q2 q3 q4\n"
        (cards / "draw.txt").write_text(names)
        (cards / "SHA256SUMS").write_text(f"{hashlib.sha256(names.encode()).hexdigest()}  draw.txt\n")
        archive = root / "cards.zip"
        with zipfile.ZipFile(archive, "w") as stream:
            for file in cards.iterdir():
                stream.write(file, file.name)
        fingerprint = hashlib.sha256(archive.read_bytes()).hexdigest()
        out, pank, ledger = root / "c", root / "pank", root / "common.jsonl"
        pank.mkdir()
        for name in names.split():
            for repeat in range(1, 4):
                row = {"card": name, "repeat": repeat, "model": run.TERRA_MODEL,
                       "grade": {"accepted": True, "pass": repeat != 3}, "cost": 0.001}
                (pank / f"{name}.{repeat}.json").write_text(json.dumps(row))
        args = ["--cards", cards, "--cards-archive", archive, "--out", out, "--ledger", ledger, "--terra-pank-out", pank]
        calls = []

        def fake(card, repeat, _cards, _out, wallet, _halt, arm):
            assert arm == "c" and wallet.model == run.TERRA_MODEL and wallet.stage == run.TERRA_C_STAGE
            assert run.b.IMAGE == run.TERRA_C_IMAGE
            transaction = wallet.begin(f"{card}.{repeat}", 0.001, 1)
            calls.append((card, repeat))
            wallet.end(transaction, "返事あり", 0.001)
            return {"card": card, "repeat": repeat, "grade": {"built": True, "pass": repeat == 1}, "cost": 0.001}

        with (patch.object(run.b.base, "post", side_effect=AssertionError("no network")),
              patch.object(run, "KEY", "local-test-only"),
              patch.object(run, "CARDS_D_SHA256", fingerprint),
              patch.object(run, "WIDTH", 1),
              patch.object(run.wallet, "LAST", datetime.datetime.max.replace(tzinfo=datetime.timezone.utc)),
              patch.object(run, "one", fake)):
            result, plan = invoke("plan-terra-c", *args)
            assert result == 0 and "gpt-6.1-terra　C" in plan and "4/4題" in plan
            assert invoke("terra-c", *args)[0] != 0
            assert invoke("terra-c", "--terra-cap", 3, *args)[0] != 0
            assert not calls and not ledger.exists()
            ledger.write_text(json.dumps({"id": "D-Terra-1", "stage": "D-Terra", "state": "返事待ち",
                                          "usd": 2.5, "attempt": 1}) + "\n")
            assert invoke("terra-c", "--terra-cap", 3, *args, "--out", pank)[0] != 0
            result, status = invoke("terra-c", "--terra-cap", 3, *args)
            assert result == 0 and len(calls) == 12, status
            result, status = invoke("terra-c", "--terra-cap", 3, *args)
            assert result == 0 and len(calls) == 12, status
            assert (root / "c.tar.gz").exists()
            assert len(run.wallet.read(ledger)) == 13
            result, report = invoke("report-terra-c", *args)
            assert result == 0 and "双方合格 4／Cのみ 0／Pankのみ 4／双方不合格 4" in report
            assert "q1" not in report and "判定保留" not in report
            (out / "q1.1.json").unlink()
            result, report = invoke("report-terra-c", *args)
            assert result == 0 and "判定保留" in report
            with patch.object(run.wallet, "LAST", datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)):
                result, status = invoke("terra-c", "--terra-cap", 3, *args)
                assert result != 0 and "期限" in status and len(calls) == 12, status
            result, status = invoke("terra-c", "--terra-cap", 0.005, *args)
            assert result != 0 and "上限" in status and len(calls) == 12, status
    print("Terra C 12件、集計、専用結果、共有帳面、復帰、期限・上限を確認。課金API呼出しは0回。")


if __name__ == "__main__":
    main()
