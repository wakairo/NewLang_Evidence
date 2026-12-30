"""Recheck the observed specialization failures against both public entrances."""
from pathlib import Path
import os
import subprocess
import sys

plain, observed, fixtures, out = (Path(arg).resolve() for arg in sys.argv[1:])
out.mkdir()
for source in sorted(fixtures.glob('*.nl')):
    for entrance in ('check', 'emit'):
        results = []
        expected_frame = source.stem in ('transient-domain', 'peer-typed-incarnation')
        for side, compiler in (('main', plain), ('observed', observed)):
            log = out / f'{source.stem}-{entrance}-{side}'
            output = log.with_suffix('.c')
            flags = ['--check'] if entrance == 'check' else ['--emit-c17-to', output]
            process = subprocess.run([compiler, *flags, source], capture_output=True,
                                     env=dict(os.environ, F29_CARRIER_MODE='observe'),
                                     timeout=45)
            log.with_suffix('.stdout').write_bytes(process.stdout)
            log.with_suffix('.stderr').write_bytes(process.stderr)
            log.with_suffix('.exit').write_text(f'{process.returncode}\n')
            observations = process.stderr.splitlines()
            trace = [line for line in observations if line.startswith((b'F29 ', b'F30 '))]
            diagnostics = [line for line in observations if line not in trace]
            assert process.returncode == 0, (log, process.stderr)
            if side == 'observed':
                frames = [line for line in trace if line.startswith(b'F29 frame ')]
                assert (len(frames) == 1 and frames[0].endswith(b' valid=0')
                        if expected_frame else not frames), (log, frames)
                assert not any(line.startswith(b'F30 body_published ') for line in trace), log
                if entrance == 'emit':
                    assert b'F30 entry_evidence value=3' in trace, log
            results.append((process.stdout, diagnostics,
                            output.read_bytes() if entrance == 'emit' else None))
        assert results[0] == results[1], source
        print(f'{source.stem} {entrance} 0 frame_refused={int(expected_frame)}')
