from hashlib import sha256
from pathlib import Path

root = Path(__file__).resolve().parent
pairs = (
    ("cases", "base-matrix", "trial"),
    ("native-cases", "base-native", "trial-native"),
    ("extra-cases", "base-extra", "qualified-extra"),
    ("extra-edges", "base-extra-edges", "qualified-extra-edges"),
)
unique_sources = set()
identical_emissions = set()
print("group\tsource\tsha256\tcheck\tc17\tidentical_c")
for directory, base, repair in pairs:
    for path in sorted((root / directory).glob("*.pank")):
        observed = [root / "comparisons" / label / path.stem for label in (base, repair)]
        outcomes = [
            [(raw / f"{label}.status").read_text().strip() for label in ("check", "default")]
            for raw in observed
        ]
        assert outcomes[0] == outcomes[1], (path, outcomes)
        digest = sha256(path.read_bytes()).hexdigest()
        unique_sources.add(digest)
        same_c = "-"
        if outcomes[1][1] == "0":
            assert (observed[0] / "default.stdout").read_bytes() == (
                observed[1] / "default.stdout"
            ).read_bytes(), path
            same_c = "yes"
            identical_emissions.add(digest)
        print(directory, path.stem, digest, *outcomes[1], same_c, sep="\t")
print(f"{len(unique_sources)} unique sources; {len(identical_emissions)} byte-identical C emissions")
