"""Check selected neighboring IF profiles and their existing proof entry points."""

import json
from pathlib import Path
import subprocess
import sys


def inserted(source, anchors):
    for anchor in anchors:
        assert source.count(anchor) == 1
        source = source.replace(anchor, "        usize(1) < usize(4);\n" + anchor)
    return source


def main():
    original, fixed, original_observer, fixed_observer, output = sys.argv[1:]
    output = Path(output)
    output.mkdir()
    production = Path("source/tests/p2175")
    frozen = Path("source/tests/r-trial8-check-if")
    definitions = {
        "two-normal-three-fields": (
            production / "normal-three-fields.nl",
            ("        replace(destination, u8(79))\n", "        replace(destination, u8(88))\n"),
        ),
        "mixed-local-return-both-orientations": (
            frozen / "mixed-return.nl",
            ("        let displaced = loan_write(valve@position)",
             "        loan_write(valve@position) { |normal| replace(normal, u8(57)) }"),
        ),
        "two-normal-no-change": (
            frozen / "unchanged.nl", ("        station@rate\n    } else",),
        ),
    }
    report = {}
    for profile, (file, anchors) in definitions.items():
        control = file.read_text()
        for variant, source in (("control", control), ("scalar", inserted(control, anchors))):
            folder = output / profile / variant
            folder.mkdir(parents=True)
            fixture = folder / "input.nl"
            fixture.write_text(source)
            outputs = []
            commands = []
            for pin, cli, observer in (
                ("before", original, original_observer), ("after", fixed, fixed_observer)
            ):
                argv = [cli, "--check", str(fixture)]
                checked = subprocess.run(argv, capture_output=True, check=False)
                (folder / f"{pin}-check.stdout").write_bytes(checked.stdout)
                (folder / f"{pin}-check.stderr").write_bytes(checked.stderr)
                commands.append({"argv": argv, "status": checked.returncode})
                assert checked.returncode == 0 and not (checked.stdout or checked.stderr), argv
                argv = [observer, str(fixture)]
                receipt = subprocess.run(argv, capture_output=True, check=False)
                (folder / f"{pin}-observer.stdout").write_bytes(receipt.stdout)
                (folder / f"{pin}-observer.stderr").write_bytes(receipt.stderr)
                commands.append({"argv": argv, "status": receipt.returncode})
                assert receipt.returncode == 0 and not receipt.stderr, argv
                outputs.append(receipt.stdout)
            assert outputs[0] == outputs[1], (profile, variant, outputs)
            report[f"{profile}/{variant}"] = commands
            print(profile, variant, outputs[1].decode(), sep="\n")
    (output / "receipts.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
