"""Join the fixed CSV book and formula sheet behind the monthly report."""
import argparse
import hashlib
import pathlib


SOURCES = {
    "G02": "798f71c516ea2cc2bafc30fe3ce04d694edaef5d43b7bf5c0b1b62eebb6685d3",
    "G12": "00c617b9bbe1f3a15d9c1d54f58367b027d8997cc3b472ce377bd06c892adbe1",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("originals", type=pathlib.Path)
    parser.add_argument("out", type=pathlib.Path)
    parser.add_argument("--bridge", type=pathlib.Path, default=pathlib.Path(__file__).with_name("monthly-report.nl"))
    args = parser.parse_args()
    modules = []
    for name, expected in SOURCES.items():
        path = args.originals / "good" / f"{name}.nl"
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            parser.error(f"unexpected source version: {path}")
        library, original_main = data.decode().rsplit("\nfn main() -> unit {", 1)
        if not original_main.endswith("}\n"):
            parser.error(f"unexpected entry point: {path}")
        modules.append(library.rstrip())
    bridge = args.bridge.read_text()
    args.out.write_text("\n\n".join([*modules, bridge]))


if __name__ == "__main__":
    main()
