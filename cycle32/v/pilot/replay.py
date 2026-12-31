"""Verify the archive and optionally re-run its saved machine grading with no API."""
import argparse
import json
from pathlib import Path
import tarfile
import tempfile

from pilot import image_identity
from records import PilotError, load
from report import file_digest, machine, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--image", help="Regrade the final snapshots with this prepared image")
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix="pank-pilot-replay-") as directory:
            extracted = Path(directory)
            with tarfile.open(args.archive) as stream:
                members = stream.getmembers()
                paths = [Path(member.name) for member in members]
                if len(set(paths)) != len(paths) or any(
                        not member.isfile() or path.is_absolute() or ".." in path.parts
                        for member, path in zip(members, paths, strict=True)):
                    raise PilotError("Unexpected archive member or path.")
                stream.extractall(extracted, filter="data")
            manifest = load(extracted / "CONTENTS.json")
            if set(manifest) != {str(path) for path in paths if path != Path("CONTENTS.json")}:
                raise PilotError("The evidence file index and archive members differ.")
            for name, digest in manifest.items():
                if file_digest(extracted / name) != digest:
                    raise PilotError(f"Reference digest mismatch for {name}.")
            state = extracted / "run"
            if file_digest(state / "released-seal.json") != load(state / "run.json")["frozen"]["seal_sha256"]:
                raise PilotError("The released seal did not match its commitment.")
            result = load(state / "report.json")
            print(json.dumps({"files_verified": len(manifest), "original_mode": result["mode"],
                              "author_cost_usd": result["cost_usd"]}))
            if args.image:
                image = image_identity(args.image)
                frozen = load(state / "run.json")["frozen"]["image"]
                if image["platform"] != frozen["platform"]:
                    raise PilotError("Replay needs the original target platform.")
                print(json.dumps({"same_image_config": image["config"] == frozen["config"],
                                  "same_image_layers": image["layers"] == frozen["layers"]}))
                # Invalidate only the temporary copies of the original grading pointers.
                fresh = extracted / "regrade"
                fresh.mkdir()
                (fresh / "objects").symlink_to(state / "objects", target_is_directory=True)
                seeds = {kind: state / "seeds" / f"{kind}.txt" for kind in ("public", "sealed")}
                for phase in result["stages"]:
                    arm, stage = phase["arm"], phase["phase"]
                    digest = phase["snapshot"].get("candidate_sha256")
                    reports = machine(fresh, arm, stage, digest, image["config"], seeds) if digest else {}
                    observed = summary(reports, stage)
                    if observed != phase["final_functional"]:
                        raise PilotError(f"The regraded final result differs for {arm} phase {stage}.")
                    print(json.dumps({"arm": arm, "phase": stage, "regraded": True,
                                      "points": observed["functional_points"],
                                      "total": observed["functional_total"]}))
    except (PilotError, OSError, ValueError) as error:
        parser.exit(1, f"Replay halted. {error}\n")


if __name__ == "__main__":
    main()
