"""Verify the original grader across Docker image stores and resume its experiment."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

CONFIG_ID = "sha256:46524007cc628ee718994cf60514b35394a247507fe9e41b5ac765f874b4a972"
MANIFEST_ID = "sha256:a7786c4dd8bcab55cdeb268e52536a25351b2c9e5c69687a0a7208201e01df21"
IMAGE_ARCHIVE_SHA = "b910c0861ce6f69972a0d0e6c579d49faee34a684eb1e33ff63b93071a1605da"
AUTHORIZATION_SHA = "e5b6ffe7c430bbbd463188471d89208679f76173bc18a59e3ca910875d68d1cc"
BROKER_SHA = "ccd138652d4c24b2ead1f845da5c02c81b9d3f8f42c8ba6f901bd2ab338fba41"


def file_sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def expected_layers(archive):
    if file_sha(archive) != IMAGE_ARCHIVE_SHA:
        raise ValueError("The supplied image archive differs from the original distribution.")
    with tarfile.open(archive) as members:
        index = json.load(members.extractfile("index.json"))
        if [entry["digest"] for entry in index["manifests"]] != [MANIFEST_ID]:
            raise ValueError("The original archive has an unexpected OCI index.")
        manifest = json.load(members.extractfile("blobs/" + MANIFEST_ID.replace(":", "/")))
        if manifest["config"]["digest"] != CONFIG_ID:
            raise ValueError("The OCI manifest does not point to the approved image config.")
        config = json.load(members.extractfile("blobs/" + CONFIG_ID.replace(":", "/")))
    if (config["os"], config["architecture"]) != ("linux", "amd64"):
        raise ValueError("The original archive does not contain the expected linux/amd64 image.")
    return config["rootfs"]["diff_ids"]


def loaded_image(state, layers, preferred):
    home = state / "grader-home"
    env = {"HOME": str(home), "DOCKER_CONFIG": str(home / ".docker"),
           "PATH": os.defpath + ":/usr/local/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
    other = MANIFEST_ID if preferred == CONFIG_ID else CONFIG_ID
    for image_id in (preferred, other):
        outcome = subprocess.run(["docker", "image", "inspect", image_id],
                                 env=env, capture_output=True, text=True, timeout=20)
        if outcome.returncode:
            continue
        image, = json.loads(outcome.stdout)
        if (image["Id"] not in (CONFIG_ID, MANIFEST_ID) or image["Os"] != "linux"
                or image["Architecture"] != "amd64" or image["RootFS"]["Layers"] != layers):
            raise ValueError("The loaded image ID, platform or root filesystem layers do not match.")
        return image_id
    raise ValueError("Load the supplied archive into the Docker engine available to the grader.")


def frozen_manifest(broker, config, fixture, excerpt):
    image = config["image_id"]
    seal = config["sealed_sha256"]
    identity = {"config": config, "image": image, "seal": seal,
                "grading": broker.frozen_files(fixture), "documents": {"pank": excerpt}}
    return {"fixture_sha256": broker.stamp(broker.encode(identity)), "image": image,
            "seal_sha256": seal, "config": config}


def check_references(broker, fixture, state, image_id):
    with tempfile.TemporaryDirectory(prefix="pank31-wsl-probe-", dir=state.parent) as workspace:
        work = Path(workspace)
        for arm, name in (("c", "select.c"), ("pank", "select-1.nl")):
            out = work / arm
            try:
                grade = broker.isolated_grade(fixture, state, image_id, arm, 1,
                                               fixture / "reference" / name, out, None)
                broker.validate_grade(grade)
                if not all(grade[gate] for gate in broker.GATES):
                    raise ValueError(grade.get("diagnostic", "Reference grading failed."))
            except (broker.BrokerError, ValueError) as error:
                log = out / "worker.log"
                if not log.is_file():
                    log = out.with_suffix(".log")
                detail = log.read_text(errors="replace")[-2500:].strip() if log.is_file() else ""
                raise ValueError(f"Keyless {arm} reference failed: {error}\n{detail}") from None
            print(f"Keyless {arm} reference: 4/4 public gates", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-only", action="store_true", help="Check the image without starting the broker.")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    fixture = root / "cycle31/c/experiments/assurance-comparison"
    state = root / "paid-state"
    source_auth = root / "pank-cycle31-authorized-run.json"
    seal = root / "pank-cycle31-sealed.json"
    excerpt = fixture / "PANK-EXCERPT.md"
    wallet = root.parent / "pank-ledger.jsonl"

    os.umask(0o077)
    if file_sha(fixture / "broker.py") != BROKER_SHA or file_sha(source_auth) != AUTHORIZATION_SHA:
        raise ValueError("The original broker or authorization does not match the delivery.")
    sys.path.insert(0, str(fixture))
    import broker

    config = broker.read_json(source_auth)
    if (broker.frozen_files(fixture) != config["graded_files_sha256"]
            or file_sha(seal) != config["sealed_sha256"] or file_sha(excerpt) != config["pank_doc_sha256"]):
        raise ValueError("A frozen grader file, Pank excerpt or sealed input has changed.")
    original = frozen_manifest(broker, config, fixture, config["pank_doc_sha256"])
    current = state / "run.json"
    with broker.locked_file(state / "broker.lock"):
        wsl_config = config | {"image_id": MANIFEST_ID}
        wsl = frozen_manifest(broker, wsl_config, fixture, config["pank_doc_sha256"])
        saved = broker.read_json(current)
        if saved not in (original, wsl):
            raise ValueError("The saved state belongs to a different experiment.")
        layers = expected_layers(root / "pank-cycle31-grader-image.tar.gz")
        image_id = loaded_image(state, layers, saved["image"])
        check_references(broker, fixture, state, image_id)
        if args.check_only:
            return
        if not os.environ.get(broker.KEY) or not wallet.is_file():
            raise ValueError("The existing wallet and owner API key are required to resume.")
        authorization = source_auth
        if image_id == MANIFEST_ID:
            authorization = root / "pank-cycle31-authorized-run-wsl.json"
            receipt = {"original_run": original, "wsl_run": wsl, "image_archive_sha256": IMAGE_ARCHIVE_SHA}
            broker.save(root / "pank-cycle31-wsl-image-receipt.json", receipt)
            broker.save(authorization, wsl_config)
            broker.save(current, wsl)
        elif saved == wsl:
            broker.save(current, original)
        print(f"Verified grader: {image_id}. Continuing with saved responses and wallet.", flush=True)

    command = [sys.executable, str(fixture / "broker.py"), "--authorized-run", str(authorization),
               "--fixture", str(fixture), "--image", image_id, "--state", str(state),
               "--wallet", str(wallet), "--seal", str(seal), "--pank-doc", str(excerpt),
               "--archive", str(root / "pank-cycle31-assurance-result.tar.gz")]
    os.execv(sys.executable, command)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
