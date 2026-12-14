#!/usr/bin/env python3
"""Inventory explicitly selected Trial 19 run directories without removing them."""

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

ELIGIBLE = ("build", "output", "tmp")
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def require(condition, message):
    if not condition:
        raise ValueError(message)


def owned(info, device):
    return info.st_uid == os.geteuid() and info.st_dev == device


@contextmanager
def directory(path, *, parent=None):
    fd = os.open(path, DIR_FLAGS, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def checked_file(parent, name, device):
    info = os.stat(name, dir_fd=parent, follow_symlinks=False)
    require(stat.S_ISREG(info.st_mode) and owned(info, device) and info.st_nlink == 1,
            f"refused nonregular, linked, or unowned file: {name}")
    return info


def contents(parent, device):
    files, directories, size = 0, 0, 0
    with os.scandir(parent) as entries:
        for entry in entries:
            info = entry.stat(follow_symlinks=False)
            require(owned(info, device), f"refused different owner or filesystem: {entry.name}")
            if stat.S_ISDIR(info.st_mode):
                with directory(entry.name, parent=parent) as child:
                    current = os.fstat(child)
                    require(os.path.samestat(info, current), "directory changed during inventory")
                    sub_files, sub_dirs, sub_size = contents(child, device)
                files += sub_files
                directories += sub_dirs + 1
                size += sub_size
            else:
                file_info = checked_file(parent, entry.name, device)
                require(os.path.samestat(info, file_info), "file changed during inventory")
                files += 1
                size += file_info.st_size
    return files, directories, size


@contextmanager
def checked_run(root_fd, name):
    require(re.fullmatch(r"run-[a-z0-9_]{8}", name), "expected a launcher run basename")
    root_stat = os.fstat(root_fd)
    with directory(name, parent=root_fd) as run_fd:
        info = os.fstat(run_fd)
        require(owned(info, root_stat.st_dev) and stat.S_IMODE(info.st_mode) == 0o700,
                "run must be an owned private directory on the parent filesystem")
        for record in ("first.raw", "first.status", "preflight.json"):
            checked_file(run_fd, record, info.st_dev)
        status_fd = os.open("first.status", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                            dir_fd=run_fd)
        with os.fdopen(status_fd, "rb") as status:
            status_info = os.fstat(status.fileno())
            require(stat.S_ISREG(status_info.st_mode) and owned(status_info, info.st_dev)
                    and re.fullmatch(rb"[0-9]{1,3}\n", status.read(5)),
                    "run has no completed status")
        yield run_fd, info.st_dev


def inventory(run_fd, device, eligible):
    result = []
    for name in eligible:
        require(name in ELIGIBLE, "only launcher build, output, or tmp may be inventoried")
        with directory(name, parent=run_fd) as target:
            require(owned(os.fstat(target), device), "target owner or filesystem changed")
            count, nested, size = contents(target, device)
        result.append(f"{name}: {count} files, {nested} nested directories, {size} logical bytes")
    return result


def remove_synthetic_probe(parent, name, device):
    # Called only for directories created by this process's synthetic launcher test.
    expected = os.stat(name, dir_fd=parent, follow_symlinks=False)
    with directory(name, parent=parent) as probe:
        info = os.fstat(probe)
        require(os.path.samestat(expected, info) and owned(info, device)
                and stat.S_IMODE(info.st_mode) == 0o700, "synthetic probe identity changed")
        require(os.listdir(probe) == ["generated"], "synthetic probe contains an unexpected entry")
        require(checked_file(probe, "generated", device).st_size == 0,
                "synthetic probe data changed")
        os.unlink("generated", dir_fd=probe)
        require(os.path.samestat(info, os.stat(name, dir_fd=parent, follow_symlinks=False)),
                "synthetic probe directory changed")
        os.rmdir(name, dir_fd=parent)


def refusal(action):
    try:
        action()
    except (OSError, ValueError):
        return
    raise ValueError("expected a guarded refusal")


def self_test(root, root_fd, apply_synthetic):
    python_dir = str(Path(sys.executable).resolve().parent)
    launcher = Path(__file__).with_name("fresh-run.py")
    fixture = """
from pathlib import Path
import os
tmp = Path(os.environ["TMPDIR"])
output = Path(os.environ["NEWLANG_OUTPUT_DIR"])
for name in ("clean", "sentinel", "link"):
    probe = tmp / name
    probe.mkdir()
    (probe / "generated").touch()
(tmp / "sentinel" / "unique").write_bytes(b"preserve synthetic original\\n")
(output / "source.nl").write_bytes(b"synthetic source\\n")
print("synthetic original log")
"""
    result = subprocess.run(
        [sys.executable, str(launcher), "--root", str(root), "--tool-dir", python_dir,
         "--min-free-bytes", "1048576", "--min-free-inodes", "32",
         "--", "python3", "-c", fixture], capture_output=True, check=True, text=True, timeout=15)
    name = Path(result.stdout.strip().removeprefix("NEWLANG_RUN_DIR=")).name
    run = root / name
    protected = (run / "first.raw", run / "first.status", run / "preflight.json",
                 run / "output" / "source.nl", run / "tmp" / "sentinel" / "unique")
    original = [path.read_bytes() for path in protected]
    with checked_run(root_fd, name) as (run_fd, device):
        print(*inventory(run_fd, device, ("tmp",)), sep="\n")
        link = run / "tmp" / "link" / "generated"
        with directory("tmp", parent=run_fd) as tmp:
            with directory("link", parent=tmp) as linked_probe:
                (run / "tmp" / "link" / "redirect").symlink_to(protected[3])
                refusal(lambda: checked_file(linked_probe, "redirect", device))
            refusal(lambda: inventory(run_fd, device, ("tmp",)))
            if apply_synthetic:
                refusal(lambda: remove_synthetic_probe(tmp, "sentinel", device))
                refusal(lambda: remove_synthetic_probe(tmp, "link", device))
                remove_synthetic_probe(tmp, "clean", device)
    require(link.is_file(), "symlink case lost its original disposable file")
    require((run / "tmp" / "link" / "redirect").is_symlink(), "symlink changed")
    require(original == [path.read_bytes() for path in protected], "protected bytes changed")
    require((run / "tmp" / "clean").is_dir() != apply_synthetic, "incorrect apply result")
    print("PASS: inventory and symlink refusal; protected originals unchanged")
    if apply_synthetic:
        print("PASS: sentinel and symlink probes refused; only fresh synthetic probe removed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run", help="basename of an existing finished launcher run")
    mode.add_argument("--self-test", action="store_true")
    parser.add_argument("--eligible", choices=ELIGIBLE, action="append")
    parser.add_argument("--apply-synthetic", action="store_true")
    args = parser.parse_args()
    if args.self_test == bool(args.eligible) or (args.apply_synthetic and not args.self_test):
        parser.error("use --run with --eligible, or --self-test with optional --apply-synthetic")
    root = args.root.absolute()
    try:
        require(root.resolve(strict=True) == root, "scratch root must have a canonical path")
        with directory(root) as root_fd:
            info = os.fstat(root_fd)
            require(info.st_uid == os.geteuid() and not info.st_mode & 0o022,
                    "scratch root must be owned with no group/world write permission")
            if args.self_test:
                self_test(root, root_fd, args.apply_synthetic)
            else:
                with checked_run(root_fd, args.run) as (run_fd, device):
                    print(*inventory(run_fd, device, dict.fromkeys(args.eligible)), sep="\n")
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"cleanup inventory: {error}", file=sys.stderr)
        return 125
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
