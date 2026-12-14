#!/usr/bin/env python3
"""Run a command in a fresh NewLang build/test root on Linux."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile


def positive_integer(value):
    if not value.isdecimal() or int(value) < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return int(value)


def parse_arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True,
                        help="existing user-owned directory for new runs")
    parser.add_argument("--tool-dir", type=Path, action="append", required=True,
                        help="approved absolute PATH directory, in search order")
    parser.add_argument("--require", action="append", default=[], metavar="TOOL")
    parser.add_argument("--min-free-bytes", type=positive_integer, required=True)
    parser.add_argument("--min-free-inodes", type=positive_integer, required=True)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if len(args.command) < 2 or args.command[0] != "--":
        parser.error("supply a command by name after --")
    args.command = args.command[1:]
    return args


def check_capacity(path, args):
    usage = os.statvfs(path)
    available_bytes = usage.f_bavail * usage.f_frsize
    available_inodes = usage.f_favail
    if (available_bytes < args.min_free_bytes or
            available_inodes < args.min_free_inodes):
        raise ValueError(
            f"capacity needs {args.min_free_bytes} bytes and "
            f"{args.min_free_inodes} inodes; available "
            f"{available_bytes} bytes and {available_inodes} inodes"
        )
    return {"free_bytes": available_bytes, "free_inodes": available_inodes}


def verified_tools(args):
    tool_dirs = []
    for supplied in args.tool_dir:
        if not supplied.is_absolute():
            raise ValueError("each --tool-dir must be absolute")
        directory = supplied.resolve(strict=True)
        if os.pathsep in str(directory) or not directory.is_dir():
            raise ValueError(f"invalid tool directory: {supplied}")
        if directory not in tool_dirs:
            tool_dirs.append(directory)
    tool_path = os.pathsep.join(map(str, tool_dirs))
    tools = {}
    for name in dict.fromkeys([args.command[0], *args.require]):
        if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.+-]*", name):
            raise ValueError(f"expected a tool name: {name}")
        found = shutil.which(name, path=tool_path)
        if not found:
            raise ValueError(f"missing executable on approved PATH: {name}")
        target = Path(found).resolve(strict=True)
        if target.parent not in tool_dirs or not target.is_file():
            raise ValueError(f"executable resolves outside approved PATH: {name}")
        # Keep the selected entry name for tools that inspect argv[0].
        tools[name] = (found, str(target))
    return tool_path, tools


def run_new_command(root, args):
    root_mode = root.stat()
    if (root.resolve(strict=True) != root or not stat.S_ISDIR(root_mode.st_mode) or
            root_mode.st_uid != os.geteuid() or root_mode.st_mode & 0o022):
        raise ValueError("root must be an owned directory with a canonical path "
                         "and no group/world write permission")

    check_capacity(root, args)
    os.umask(0o077)
    run = Path(tempfile.mkdtemp(prefix="run-", dir=root))
    print(f"NEWLANG_RUN_DIR={run}", flush=True)
    with (run / "first.raw").open("xb") as raw, (run / "first.status").open("x") as status_file:
        status = 125
        try:
            build = run / "build"
            output = run / "output"
            tmp = run / "tmp"
            for directory in (build, output, tmp):
                directory.mkdir()
            capacity = check_capacity(run, args)
            tool_path, tools = verified_tools(args)
            with (run / "preflight.json").open("x") as preflight:
                json.dump({"capacity": capacity, "path": tool_path,
                           "tools": {name: target for name, (_, target) in tools.items()}},
                          preflight, indent=2)
                preflight.write("\n")
            env = os.environ.copy()
            env.update(PATH=tool_path, NEWLANG_RUN_DIR=str(run),
                       NEWLANG_BUILD_DIR=str(build), NEWLANG_OUTPUT_DIR=str(output),
                       TMPDIR=str(tmp), TMP=str(tmp), TEMP=str(tmp),
                       PYTHONDONTWRITEBYTECODE="1")
            completed = subprocess.run(
                args.command, executable=tools[args.command[0]][0], cwd=run,
                env=env, stdin=subprocess.DEVNULL, stdout=raw, stderr=subprocess.STDOUT,
                check=False,
            )
            status = completed.returncode if completed.returncode >= 0 else 128 - completed.returncode
        except (OSError, ValueError) as error:
            diagnostic = f"fresh-run: {error}\n"
            raw.write(diagnostic.encode("utf-8", errors="backslashreplace"))
            print(diagnostic, end="", file=sys.stderr)
        except KeyboardInterrupt:
            status = 130
        finally:
            raw.flush()
            status_file.write(f"{status}\n")
    return status


def main():
    args = parse_arguments()
    try:
        return run_new_command(args.root.absolute(), args)
    except (OSError, ValueError) as error:
        print(f"fresh-run: {error}", file=sys.stderr)
        return 125


if __name__ == "__main__":
    raise SystemExit(main())
