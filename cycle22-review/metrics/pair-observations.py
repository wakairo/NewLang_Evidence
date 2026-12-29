"""Pair the two fixed compiler binaries, alternating their order for each source."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "tdata"))
from measure import execute

compilers = {name: root / f"build-{name}/newlangc" for name in ("base", "candidate")}


def replay(item):
    index, source = item
    row = {"name": str(source.relative_to(root))}
    named = ("base", "candidate") if index % 2 == 0 else ("candidate", "base")
    with TemporaryDirectory(dir=root / "tmp") as tmp:
        directory = Path(tmp)
        for name in named:
            compiler = compilers[name]
            for mode in ("check", "emit"):
                args = (["--check"] if mode == "check" else [])
                data, diagnostic_output = execute([compiler, *args, source], directory)
                row[f"{name}_{mode}"] = data
    return row


if sys.argv[1] == "f":
    sources = sorted((root / "corpus-f").glob("*/*.nl"))
    assert len(sources) == 20389
    with (root / "paired-public-f.jsonl").open("x") as f, ThreadPoolExecutor(2) as pool:
        for i, row in enumerate(pool.map(replay, enumerate(sources)), start=1):
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            if i % 1000 == 0:
                f.flush()
                print(i, flush=True)
    print(len(sources))
else:
    sources = [
        root / "originals/good/G07.nl", root / "originals/changed/V07.nl",
        root / "originals/bad/B19.nl", root / "S30.pank",
    ]
    with (root / "focus-paired.jsonl").open("x") as f:
        for repeat in range(3):
            for source in sources:
                row = replay((repeat, source))
                row["repeat"] = repeat
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                print(repeat, source.name,
                      [(k, v["outcome"], v["cpu_s"], v["peak_rss_kib"])
                       for k, v in row.items() if isinstance(v, dict)], flush=True)
