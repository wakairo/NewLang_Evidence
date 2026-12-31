#!/usr/bin/env python3
"""Run or preflight this kit's keyless public grader from the ledger directory."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


KEY_NAME = "PANK_PILOT_OPENAI_KEY"
DEFAULT_BUILD = Path.home() / "pank-v30-recovery-compiler/build-frontend/newlangc"


def run_owner(kit, *args, capture=False):
    return subprocess.run(
        [sys.executable, "owner.py", *map(str, args)],
        cwd=kit,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        check=True,
    ).stdout


def preflight(kit, compiler):
    sys.path.insert(0, str(kit))
    import owner

    fixture = owner.Fixture()
    with tempfile.TemporaryDirectory(prefix="pank-wsl-preflight-") as temporary:
        directory = Path(temporary)
        for arm, name in owner.ARMS.items():
            source = fixture.inputs[name]
            owner.pilot.save(directory / owner.filename(arm, 1, "reply"), {
                "fixture": fixture.sha, "arm": arm, "attempt": 1,
                "state": "completed", "candidate": source,
                "candidate_sha256": owner.digest(source), "edit_error": None,
            })
            grade = owner.grade(fixture, directory, arm, 1, compiler if arm == "pank" else None)
            if grade.get("stopped_at") or set(grade.get("groups", {})) != {"strict", "sanitizers"}:
                details = grade.get("diagnostic", grade.get("stopped_at", "expected two native configurations"))
                raise SystemExit(f"{arm} の事前確認に失敗しました。\n{details}")
            print(f"{arm} の隔離ビルド・公開テスト経路を確認しました。", flush=True)


def grade_pending(kit, compiler):
    status = json.loads(run_owner(kit, "report", capture=True))
    pending = status["waiting_for_public_grade"]
    if pending:
        receipts = Path.home() / "pank-v30-recovery-receipts" / status["fixture"]
        receipts.mkdir(mode=0o700, parents=True, exist_ok=True)
        for label in pending:
            match = re.fullmatch(r"([0-9]+)-(c|pank)", label)
            if match is None:
                raise SystemExit(f"owner.py が返した判定対象が不正です {label!r}")
            attempt, arm = match.groups()
            receipt = receipts / f"{label}.feedback.json"
            if not receipt.exists():
                extra = ["--compiler", compiler] if arm == "pank" else []
                print(f"{label} の公開判定を実行します。", flush=True)
                run_owner(kit, "grade", arm, int(attempt), "--receipt", receipt, *extra)
            run_owner(kit, "import-feedback", arm, int(attempt), "--receipt", receipt)
            print(f"{label} の公開判定を取り込みました。", flush=True)
    else:
        print("公開判定待ちの候補はありません。", flush=True)
    run_owner(kit, "report")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", type=Path, default=os.environ.get("PANK_RECOVERY_COMPILER", DEFAULT_BUILD))
    parser.add_argument("--check", action="store_true", help="preflight both arms using the kit's starter programs")
    args = parser.parse_args()
    kit = Path.cwd()
    if not all((kit / item).is_file() for item in ("owner.py", "grade.py", "base.c", "base.nl")):
        parser.error("区間台帳キットの v2568/audit30/recovery-ledger ディレクトリで実行してください。")
    compiler = args.compiler.expanduser().resolve()
    os.environ.pop(KEY_NAME, None)
    os.umask(0o077)
    sys.dont_write_bytecode = True
    try:
        if args.check:
            if not compiler.is_file() or not os.access(compiler, os.X_OK):
                parser.error(f"固定Pankコンパイラを指定してください {compiler}")
            preflight(kit, compiler)
        else:
            grade_pending(kit, compiler)
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from None
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise SystemExit(str(error)) from None


if __name__ == "__main__":
    main()
