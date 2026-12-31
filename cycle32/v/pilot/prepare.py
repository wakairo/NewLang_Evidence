"""Build the fixed pilot environment and preserve keyless preparation receipts."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import shutil

from oracle import suite
from pilot import FIXED_SOURCE, image_identity
from records import PilotError, now, put, save, sha

ROOT = Path(__file__).resolve().parent
FORMAL = "4a293a94e3d2028b92902f87e0d197b66467ac23"
FRAMA = "framac/frama-c@sha256:c20cef2539b163c4bcb005b26342249bdcc0e9adaf0f53580872fe105a35242a"
DOWNLOADS = {
    "cbmc.deb": ("https://github.com/diffblue/cbmc/releases/download/cbmc-6.11.0/"
                 "ubuntu-24.04-cbmc-6.11.0-Linux.deb",
                 "b3721aa541038384d7801ea3aeabbcddc3e8845ac8f1cbff637cf8dec7481ac8"),
    "lean.tar.zst": ("https://github.com/leanprover/lean4/releases/download/v4.34.1/"
                     "lean-4.34.1-linux.tar.zst",
                     "47bf4bbd78f70c2e9670598ab7124d92b6efb7330ff33e5fbb4030f6fd72e4e4"),
}
REFERENCE = "docs/reference/NewLang_v0_spec.md"
COMPILER_TREE = "1eddf197ccd5606e2e5b7d301abcba629b2b5a85"


def call(command, directory, label, *, expected=0, timeout=600):
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / label
    save(target.with_suffix(".command.json"), {"argv": [str(x) for x in command], "time": now()})
    with target.with_suffix(".stdout").open("wb") as out, target.with_suffix(".stderr").open("wb") as err:
        try:
            code = subprocess.run(command, stdout=out, stderr=err, timeout=timeout, check=False).returncode
        except subprocess.TimeoutExpired:
            code = 124
    save(target.with_suffix(".status.json"), {"status": code, "expected": expected, "time": now()})
    return (code == expected) if expected is not None else (code != 0 and code != 124)


def pull_inputs(args, logs, private_cache):
    import hashlib

    inputs = private_cache.resolve()
    inputs.mkdir(parents=True, exist_ok=True)
    for checkout, rev, archive in [
        (args.compiler, FIXED_SOURCE, "pank-source.tar.gz"),
        (args.formal, FORMAL, "formal.tar.gz"),
    ]:
        resolved = subprocess.check_output(["git", "-C", str(checkout), "rev-parse", rev + "^{commit}"],
                                           text=True).strip()
        assert resolved == rev
        if not call(["git", "-C", checkout, "archive", "--format=tar.gz", "-o", inputs / archive, rev],
                    logs, archive.split(".")[0]):
            raise PilotError("A fixed checkout could not be archived.")
    for name, (url, digest) in DOWNLOADS.items():
        target = inputs / name
        if not target.exists() and not call(["curl", "--fail", "--silent", "--show-error", "--location",
                                             "--retry", "2", "-o", target, url], logs, name.split(".")[0]):
            target.unlink(missing_ok=True)
            raise PilotError("A pinned tool download failed.")
        with target.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != digest:
            raise PilotError(f"The pinned hash for {name} does not match the downloaded artifact.")
    digests = {}
    for file in sorted(inputs.iterdir()):
        if file.name in [*DOWNLOADS, "formal.tar.gz", "pank-source.tar.gz"]:
            with file.open("rb") as stream:
                digests[file.name] = hashlib.file_digest(stream, "sha256").hexdigest()
    save(logs / "inputs.json", {"compiler": FIXED_SOURCE, "formal": FORMAL, "sha256": digests})
    return inputs


def check_tools(image, frama, output, stage):
    flags = ["docker", "run", "--rm", "--pull=never", "--network", "none", "--read-only",
             "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", "64",
             "--cpus", "2", "--memory", "4g", "--user", "65534:65534",
             "--tmpfs", "/tmp:rw,exec,nosuid,nodev,size=512m",
             "--mount", f"type=bind,src={stage},dst=/calibration,readonly"]
    primary = flags + ["--env", "HOME=/tmp", image]
    formal = ([item for index, item in enumerate(flags)
               if item != "--user" and (index == 0 or flags[index - 1] != "--user")]
              + ["--env", "XDG_CACHE_HOME=/tmp", frama]) if frama else primary
    checks = [
        ("packages", ["cat", "/usr/local/share/pilot-packages.tsv"], 0),
        ("gcc", ["gcc-14", "--version"], 0),
        ("newlang", ["newlangc", "--version"], 0),
        ("pank-check-and-generated-c", ["sh", "/calibration/run-probe.sh"], 0),
        ("frama-c", ["frama-c", "-version"], 0),
        ("wp", ["sh", "/calibration/wp.sh"], 0),
        ("why3", ["sh", "/calibration/why3.sh"], 0),
        ("lean", ["sh", "/calibration/lean.sh"], 0),
        ("cbmc", ["sh", "/calibration/cbmc.sh"], 0),
        ("eva", ["sh", "/calibration/eva.sh"], 0),
    ]
    return {label: call((formal if label in {"frama-c", "wp", "eva"} else primary) + command,
                        output, label, expected=expected, timeout=180)
            for label, command, expected in checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", required=True, type=Path)
    parser.add_argument("--formal", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--image", default="pank-cycle32-pilot:prepared")
    parser.add_argument("--apt-ca", type=Path, help="Optional trusted CA bundle for the Docker build's HTTPS transport")
    parser.add_argument("--reuse-image", action="store_true", help="Check an existing image for a keyless mock")
    args = parser.parse_args()
    try:
        dest = args.out.resolve()
        if dest.is_relative_to(ROOT) or (dest.exists() and any(dest.iterdir())):
            raise PilotError("Use an empty new preparation directory outside the experiment checkout.")
        dest.mkdir(parents=True, exist_ok=True)
        save(dest / "started.json", {"time": now(), "compiler": FIXED_SOURCE, "formal": FORMAL})
        logs = dest / "logs"
        call(["uname", "-smr"], logs, "host")
        call(["cat", "/etc/os-release"], logs, "host-release")
        call(["docker", "version", "--format", "{{.Server.Version}}"], logs, "docker")
        spec = subprocess.check_output(["git", "-C", str(args.compiler), "show",
                                        f"{FIXED_SOURCE}:{REFERENCE}"])
        put(dest / "PANK-SPEC.md", spec)
        put(dest / "C-TOOLS.md", (ROOT / "C-TOOLS.md").read_bytes())
        examples = [case for case in suite(1, 0) if case["id"] in
                    {"1a.1", "1a.2", "1b.3", "1c.2", "2a.2", "3a.3", "4a.2"}]
        # Provide an independently frozen public subset; sealed fixture values are never mounted.
        save(dest / "public-examples.json", examples)
        if not args.reuse_image:
            if not args.formal or not args.cache:
                raise PilotError("Pass the fetched formal-proof checkout and a separate tool cache.")
            inputs = pull_inputs(args, logs, args.cache)
            args_list = ["docker", "build", "--platform", "linux/amd64", "--progress=plain",
                         "--build-context", f"tool_inputs={inputs}", "-t", args.image]
            if args.apt_ca:
                args_list.extend(["--secret", f"id=apt_ca,src={args.apt_ca.resolve()}"])
            args_list.append(ROOT)
            if not call(args_list, logs, "docker-build", timeout=3600):
                raise PilotError(f"The pinned Docker image did not build. See {logs / 'docker-build.stderr'}.")
        identified = image_identity(args.image)
        frama = None
        if not args.reuse_image:
            if not call(["docker", "pull", "--platform", "linux/amd64", FRAMA],
                        logs, "docker-frama-pull", timeout=1200):
                raise PilotError("Could not prepare the fixed official Frama-C image.")
            frama = image_identity(FRAMA)
        with TemporaryDirectory(prefix="pank-pilot-calibration-") as stage:
            public = Path(stage) / "calibration"
            shutil.copytree(ROOT / "calibration", public)
            public.chmod(0o755)
            for file in public.iterdir():
                if file.is_file():
                    file.chmod(0o444)
            checks = check_tools(identified["config"], frama["config"] if frama else None,
                                 logs, public)
        content = {file.relative_to(dest).as_posix(): sha(file.read_bytes())
                   for file in sorted(dest.rglob("*")) if file.is_file()}
        save(dest / "manifest.json", {"schema": 1, "files": content, "checks": checks,
             "compiler": FIXED_SOURCE, "compiler_tree": COMPILER_TREE, "formal_proof": FORMAL,
              "image": identified, "frama_image": frama,
             "frama_reference": FRAMA if frama else None,
             "paid_readiness": bool(frama) and all(checks.values()),
             "time": now()})
        print(dest / "manifest.json")
        if not all(checks.values()):
            print("The receipt lists the tool checks still pending.", file=sys.stderr)
    except (PilotError, OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Preparation halted. {error}\n")


if __name__ == "__main__":
    main()
