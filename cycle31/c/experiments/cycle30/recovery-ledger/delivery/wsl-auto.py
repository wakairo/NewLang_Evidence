#!/usr/bin/env python3
"""Finish the existing recovery-ledger session using the kit's owner.py."""

import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile


KEY_NAME = "PANK_PILOT_OPENAI_KEY"
TERMINAL_LIMITS = {"money", "request length", "deadline"}


def run_owner(kit, *args, capture=False, api_key=None):
    command = [sys.executable, "owner.py", *map(str, args)]
    env = os.environ.copy()
    env.pop(KEY_NAME, None)
    if api_key is not None:
        env[KEY_NAME] = api_key
    if args[0] not in {"step", "import-feedback"}:
        return subprocess.run(
            command, cwd=kit, env=env, text=True, check=True,
            stdout=subprocess.PIPE if capture else None,
        ).stdout

    # Let owner.py complete its ledger or feedback write on Ctrl-C.
    with subprocess.Popen(command, cwd=kit, env=env, start_new_session=True) as process:
        interrupted = False
        while True:
            try:
                code = process.wait()
                break
            except KeyboardInterrupt:
                if not interrupted:
                    print("処理中の1件が記録に反映されるのを待ってから停止します。", flush=True)
                interrupted = True
        if code:
            raise subprocess.CalledProcessError(code, command)
        if interrupted:
            raise KeyboardInterrupt


def compiler_args(arm, compiler):
    if arm == "c":
        return []
    if not compiler.is_file() or not os.access(compiler, os.X_OK):
        raise ValueError(f"固定Pankコンパイラを --compiler で指定してください。 {compiler}")
    return ["--compiler", compiler]


def grade_pending(kit, status, compiler):
    directory = Path.home() / "pank-v30-recovery-receipts" / status["fixture"]
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    for label in status["waiting_for_public_grade"]:
        match = re.fullmatch(r"([0-9]+)-(c|pank)", label)
        if not match or int(match[1]) < 1:
            raise ValueError(f"owner.py が返した判定対象が不正です。 {label!r}")
        attempt, arm = int(match[1]), match[2]
        receipt = directory / f"{label}.feedback.json"
        if not receipt.exists():
            print(f"{label} 公開判定", flush=True)
            with tempfile.TemporaryDirectory(prefix="grade-", dir=directory) as temporary:
                draft = Path(temporary) / receipt.name
                run_owner(kit, "grade", arm, attempt, "--receipt", draft, *compiler_args(arm, compiler))
                try:
                    os.link(draft, receipt)
                except FileExistsError:
                    pass  # owner.py validates the receipt already there.
        run_owner(kit, "import-feedback", arm, attempt, "--receipt", receipt)
        numbers = json.loads(receipt.read_text())
        result = f"{numbers['test_groups']}/{numbers['total_groups']}群" if "total_groups" in numbers else "診断記録"
        print(f"{label} 公開判定を取り込みました。 {result}", flush=True)


def archive_matches(existing, new):
    if existing.is_symlink() or not existing.is_file():
        return False
    try:
        with tarfile.open(existing, "r:gz") as prior, tarfile.open(new, "r:gz") as current:
            old_entries = iter(prior)
            for member in current:
                other = next(old_entries, None)
                if (other is None or not other.isfile() or other.name != member.name
                        or other.size != member.size
                        or prior.extractfile(other).read() != current.extractfile(member).read()):
                    return False
            return next(old_entries, None) is None
    except (OSError, EOFError, tarfile.TarError):
        return False


def finish(kit, destination, status):
    for arm, reason in sorted(status["pending_or_limit"].items()):
        description = {"money": "残予算では次の送信を予約できません。",
                       "deadline": "試行期限に達しました。",
                       "request length": "次のリクエストがキットの長さ上限に達しました。"}
        print(f"{arm} {description[reason]}", flush=True)
    stem = destination.name.removesuffix(".tar.gz")
    with tempfile.TemporaryDirectory(prefix="pank-final-", dir=destination.parent) as temporary:
        draft = Path(temporary) / "result.tar.gz"
        run_owner(kit, "pack", "--archive", draft, capture=True)
        path = destination
        index = 1
        while True:
            try:
                os.link(draft, path)
                break
            except FileExistsError:
                if archive_matches(path, draft):
                    break
                path = destination.with_name(f"{stem}-{index}.tar.gz")
                index += 1
    print(f"最終アーカイブ {path}", flush=True)


def run_until_complete(kit, compiler, destination):
    while True:
        status = json.loads(run_owner(kit, "report", capture=True))
        if status["waiting_for_public_grade"]:
            grade_pending(kit, status, compiler)
            continue

        blocked = {arm: reason for arm, reason in status["pending_or_limit"].items()
                   if reason not in TERMINAL_LIMITS}
        if blocked:
            reasons = "\n".join(f"{arm} {reason}" for arm, reason in sorted(blocked.items()))
            raise ValueError(f"帳面または応答に確認が必要な状態があり、送信を停止しました。\n{reasons}")
        step = status["next"]
        if step is None:
            finish(kit, destination, status)
            return

        match = re.fullmatch(r"python3 owner\.py step (c|pank)", step["command"])
        if match is None:
            raise ValueError("owner.py が返した次の操作を認識できません。")
        arm = match[1]
        compiler_args(arm, compiler)
        key = os.environ.get(KEY_NAME, "")
        if not key:
            raise ValueError(f"送信を続けるには {KEY_NAME} を環境変数に設定してください。")
        print(f"{step['attempt']:02}-{arm} 送信。予約額 ${step['reserve_usd']:.6f}", flush=True)
        run_owner(kit, "step", arm, api_key=key)


def main():
    home = Path.home()
    default_kit = home / "pank-v30-recovery-kit/v2568/audit30/recovery-ledger"
    default_compiler = home / "pank-v30-recovery-compiler/build-frontend/newlangc"
    if not default_compiler.is_file():
        default_compiler = home / "pank-v30-checkpoint-compiler/build-frontend/newlangc"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, default=default_kit)
    parser.add_argument("--compiler", type=Path, default=os.environ.get("PANK_RECOVERY_COMPILER", default_compiler))
    parser.add_argument("--archive", type=Path, default=home / "pank-v30-recovery-ledger-final.tar.gz")
    args = parser.parse_args()
    kit = args.kit.expanduser().resolve()
    compiler = args.compiler.expanduser().resolve()
    destination = args.archive.expanduser().absolute()
    if not all((kit / name).is_file() for name in ("owner.py", "grade.py", "BASE.md", "CONFLICT.md")):
        parser.error(f"--kit に既存キットの recovery-ledger ディレクトリを指定してください。 {kit}")
    if not destination.parent.is_dir():
        parser.error(f"--archive の保存先ディレクトリがありません。 {destination.parent}")

    os.umask(0o077)
    try:
        with (home / ".pank-v30-recovery-auto.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError("このホームディレクトリですでに自動運転が実行中です。") from None
            run_until_complete(kit, compiler, destination)
    except subprocess.CalledProcessError as error:
        print("上のエラーで停止しました。帳面と途中結果はそのままです。", file=sys.stderr)
        raise SystemExit(error.returncode) from None
    except KeyboardInterrupt:
        print("中断しました。続けるときは同じコマンドを再実行してください。", file=sys.stderr)
        raise SystemExit(130) from None
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from None


if __name__ == "__main__":
    main()
