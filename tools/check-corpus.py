"""Compare first semantic diagnostics on the tracked fixed corpus."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import sys

compiler, root = (Path(argument).resolve() for argument in sys.argv[1:])
names = [line.split('\t')[0] for line in (root / 'ci/minimum/corpus.tsv').read_text().splitlines()]
code = re.compile(rb'error(?:\([^\n]*?\))?\[([^\]\n]+)\]')

def line(name):
    result = subprocess.run([compiler, '--check', name], cwd=root, capture_output=True, timeout=60)
    first = code.search(result.stderr)
    assert result.returncode in (0, 3, 4), (name, result.returncode, result.stderr)
    return (name, result.returncode, first[1].decode() if first else '-')

with ThreadPoolExecutor(max_workers=3) as pool:
    for result in pool.map(line, names):
        print(*result, sep='\t')
