"""Terra用の入口、再開、比較を、架空のカードと測定結果で検査する。外への送信はしない。"""
import contextlib
import datetime
import hashlib
import io
import json
import math
import pathlib
import sys
import tempfile
import zipfile
from unittest.mock import patch

sys.dont_write_bytecode = True
import run


def invoke(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), patch.object(sys, "argv", ["run.py", *map(str, args)]):
        try:
            result = run.main()
        except SystemExit as error:
            return error.code, out.getvalue()
    return result, out.getvalue()


def attempt(card, repeat, _cards, _out, wallet, _halt):
    assert wallet.model == run.TERRA_MODEL
    entry = wallet.begin(f"{card}.{repeat}", 0.001, 1)
    wallet.end(entry, "返事あり", 0.001)
    return {
        "card": card, "repeat": repeat, "files": {"port.nl": "edited\n"},
        "compiles": [{"refused": True, "codes": ["EXAMPLE"], "code": "draft\n"},
                     {"refused": False, "codes": [], "code": "edited\n"}],
        "grade": {"accepted": True, "pass": repeat == 1},
        "cost": 0.001,
    }


def main():
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder)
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
        out = root / "terra"
        luna = root / "luna"
        ledger = root / "ledger.jsonl"
        args = ("--cards", cards, "--out", out, "--luna-out", luna, "--ledger", ledger)
        terra = ("terra", "--terra-cap", "1", "--cards-archive", archive, *args)
        calls = []

        def fake(*args):
            calls.append(args[:2])
            return attempt(*args)

        with (patch.object(run.b.base, "post", side_effect=AssertionError("no network in this test")),
              patch.object(run, "KEY", "test-only"),
              patch.object(run, "CARDS_D_SHA256", fingerprint),
              patch.object(run, "WIDTH", 1),
              patch.object(run.wallet, "LAST", datetime.datetime.max.replace(tzinfo=datetime.timezone.utc)),
              patch.object(run, "one", fake)):
            result, status = invoke("plan-terra", "--cards-archive", archive, *args)
            assert result == 0 and run.TERRA_MODEL in status and "4/4" in status
            assert invoke("terra", *args)[0] != 0
            assert not calls and not ledger.exists()
            result, status = invoke(*terra)
            assert result == 0 and len(calls) == 12, (result, status)
            result, status = invoke(*terra)
            assert result == 0 and len(calls) == 12, (result, status)
            rows = list(run.wallet.read(ledger).values())
            assert len(rows) == 12 and {row["stage"] for row in rows} == {run.TERRA_STAGE}
            assert math.isclose(sum(row["usd"] for row in rows), 0.012)
            assert {json.loads(file.read_text())["model"] for file in out.glob("*.json")} == {run.TERRA_MODEL}
            result, report = invoke("report-terra", *args)
            assert result == 0 and "4/12" in report and "EXAMPLE 12" in report
            assert (root / "terra.tar.gz").is_file()
            (out / "other.json").write_text("{}")
            assert invoke("report-terra", *args)[0] != 0
    print("Terraの準備、実行入口、再開、試行の隔離、集計を確認。課金API呼出しは0回。")


if __name__ == "__main__":
    main()
