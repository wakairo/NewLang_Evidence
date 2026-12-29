"""Compare the source-level C17 entry on the same frozen public inventory."""
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

root = Path.cwd()
diagnostic = re.compile(r'error\([^\n]*?\)\[([^\]]+)\]')
with (root / 'historical-inputs.tsv').open() as inv, (root / 'emit-public.jsonl').open('w') as output:
    for index, source in enumerate(csv.DictReader(inv, delimiter='\t')):
        path = root / 'corpus' / (source['blob'][:16] + '.nl')
        order = ('base', 'head') if index % 2 == 0 else ('head', 'base')
        with tempfile.TemporaryDirectory(dir=root) as directory:
            for side in order:
                compiler = root / f'build-{side}' / 'newlangc'
                out = Path(directory) / f'{side}.c'
                marker = b'Track F retained prior output\n'
                out.write_bytes(marker)
                before = out.stat()
                started = time.monotonic()
                with tempfile.TemporaryFile() as details:
                    proc = subprocess.Popen([compiler, '--emit-c17-to', out, path],
                                            stderr=details, stdout=subprocess.DEVNULL)
                    _, status, usage = os.wait4(proc.pid, 0)
                    proc.returncode = os.waitstatus_to_exitcode(status)
                    details.seek(0)
                    match = diagnostic.search(details.read().decode('utf-8', 'replace'))
                elapsed = time.monotonic() - started
                contents = out.read_bytes()
                kept = (contents == marker and before.st_ino == out.stat().st_ino
                        and before.st_mtime_ns == out.stat().st_mtime_ns)
                record = dict(subject=source['subject'], blob=source['blob'], variant=side,
                              exit=proc.returncode, diagnostic=match[1] if match else '-',
                              wall_seconds=round(elapsed, 6), peak_rss_kib=usage.ru_maxrss,
                              output_sha256=hashlib.sha256(contents).hexdigest(),
                              sentinel_preserved=kept if proc.returncode else None)
                print(json.dumps(record, separators=(',',':')), file=output, flush=True)
