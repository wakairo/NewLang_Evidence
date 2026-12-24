"""Measure ordinary public fixture allocations and strict generated C behavior."""

import csv
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


records = Path(__file__).resolve().parent
root, compiler = (Path(argument).resolve() for argument in sys.argv[1:3])
trace = root / 'tests/p2429/trace.c'

CASES = (
    ('public/S1x.nl', (1, 4)),
    ('public/S1o-direct.nl', (1, 4)),
    ('public/S1o-order.nl', (1, 4)),
    ('public/S1o-sametype.nl', (4, 4)),
    ('public/S2x.nl', ()),
    ('public/S2o-copy.nl', ()),
    ('public/S2o-wildcard.nl', ()),
    ('supplemental/both-bound.nl', (1, 4)),
    ('supplemental/reverse-types.nl', (4, 1)),
    ('supplemental/same-layout-types.nl', (4, 4)),
    ('supplemental/first-in-helper.nl', (1, 4)),
    ('supplemental/same-layout-signed-value.nl', (4, 4)),
    ('named_borrowed.nl', (1,)),
)


def success(*command, environment=None):
    run = subprocess.run(command, capture_output=True, env=environment, timeout=90)
    if run.returncode != 0 or run.stderr:
        raise AssertionError((command, run.returncode, run.stdout, run.stderr))
    return run.stdout


def scenarios(sizes):
    failures = ((0, 0),)
    if sizes:
        failures += ((1, 0),)
    if len(sizes) == 2:
        failures += ((2, 0), (1, 1))
    for fail, later in failures:
        events = []
        for request, size in enumerate(sizes, 1):
            if fail and (request == fail or later and request > fail):
                events.append(f'N{request}:{size}')
            else:
                events.extend((f'A{request}:{size}', f'F{request}:{size}'))
        yield fail, later, ' '.join(events)


def run_matrix(output_path):
    measurements = 0
    flags = ('-std=c17', '-pedantic-errors', '-Wall', '-Wextra', '-Werror',
             '-fno-builtin-malloc', '-fno-builtin-free', '-DP2429_TRACE_SIZES')
    variants = (
        ('gcc-14', 'none'), ('gcc-14', 'address,undefined'),
        ('clang-23', 'none'), ('clang-23', 'address,undefined'),
    )
    with TemporaryDirectory(prefix='p2468-public-') as temporary, output_path.open('w') as output:
        working = Path(temporary)
        rows = csv.writer(output, delimiter='\t', lineterminator='\n')
        rows.writerow(('fixture', 'source_sha256', 'c17_sha256', 'host', 'sanitizers', 'optimization',
                       'failed_request', 'fail_subsequent', 'expected_trace', 'actual_trace'))
        for name, sizes in CASES:
            source = root / 'tests/p2468' / name if '/' not in name else records / name
            assert not success(compiler, '--check', source), name
            generated = success(compiler, source)
            c17 = working / 'generated.c'
            c17.write_bytes(b'/* previous C17 output */\n')
            assert not success(compiler, '--emit-c17-to', c17, source), name
            assert generated and c17.read_bytes() == generated, name
            provenance = name, sha256(source.read_bytes()).hexdigest(), sha256(generated).hexdigest()
            executable = working / 'native'
            for host, sanitizer in variants:
                instrument = () if sanitizer == 'none' else (
                    f'-fsanitize={sanitizer}', '-fno-sanitize-recover=all', '-fno-omit-frame-pointer',
                    '-fno-pie', '-no-pie',
                )
                for optimization in ('-O0', '-O2'):
                    success(host, *flags, *instrument, optimization, c17, trace,
                            '-Wl,--wrap=malloc,--wrap=free', '-o', executable)
                    for fail, later, expected in scenarios(sizes):
                        environment = dict(os.environ, P2429_FAIL=str(fail), P2429_LATER=str(later),
                                           ASAN_OPTIONS='detect_leaks=1:halt_on_error=1',
                                           UBSAN_OPTIONS='halt_on_error=1')
                        actual = success(executable, environment=environment).decode().strip()
                        rows.writerow((*provenance, host, sanitizer, optimization,
                                       fail, later, expected or '-', actual or '-'))
                        if expected != actual:
                            raise AssertionError((name, host, sanitizer, optimization, fail, later,
                                                  expected, actual))
                        measurements += 1
            print(f'{name}: CHECK, identical named and stdout C17, native traces match', flush=True)
    assert measurements == 328
    print(f'{measurements}/{measurements} strict native observations matched', flush=True)


run_matrix(Path(sys.argv[3]).resolve())
