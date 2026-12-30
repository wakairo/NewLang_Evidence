"""Compare all stable public ledger outcomes, diagnostic codes and allocation traces."""
import json
from pathlib import Path
import sys

def stable(data):
    if isinstance(data, dict):
        return {key: stable(value) for key, value in data.items() if key != 'seconds'}
    if isinstance(data, list):
        return [stable(value) for value in data]
    return data

old, new = (stable(json.loads(Path(path).read_text())) for path in sys.argv[1:])
assert old == new, [name for name in old.keys() | new.keys() if old.get(name) != new.get(name)]
print(f'Matched {len(new)} public cases, named outputs and native results.')
