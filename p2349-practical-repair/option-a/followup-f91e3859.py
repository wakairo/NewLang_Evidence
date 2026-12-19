from pathlib import Path
import hashlib
import subprocess

root = Path(__file__).resolve().parent
out = root / 'followup-f91e3859'
out.mkdir(exist_ok=False)
binary = Path('/workspace/scratch/p2349/build/newlangc')
binary_hash = hashlib.sha256(binary.read_bytes()).hexdigest()
source = """sum Record { Data(u8), Blank }

fn scan(table: Array<Record,2>, start: usize) -> u8 {
    let result = loan_read(table) { |original|
        let slice = array_span(original);
        let extent = len(slice);
        loop (position = start) {
            if (position < extent) {
                let packet = read(element(slice, usize(1)));
                let octet = match packet {
                    Data(value) => { value },
                    Blank => { u8(93) },
                };
                if (octet == u8(0)) {
                    continue(position + usize(1));
                } else {
                    break octet;
                }
            } else {
                break u8(17);
            }
        }
    };
    let report = Record::Data(result);
    match report {
        Data(value) => { value },
        Blank => { u8(113) },
    }
}

fn main() -> unit {
    let zero = Array<Record,2>{Record::Data(u8(101)), Record::Data(u8(0))};
    let data = Array<Record,2>{Record::Data(u8(102)), Record::Data(u8(58))};
    let blank = Array<Record,2>{Record::Data(u8(103)), Record::Blank};
    let padded = scan(zero, usize(0));
    let found = scan(data, usize(0));
    let absent = scan(blank, usize(0));
    assert(padded == u8(17));
    assert(found == u8(58));
    assert(absent == u8(93));
    unit
}
"""
positive = out / 'singleton-local-copy.nl'
positive.write_text(source)
negative = out / 'captured-occurrence-change.nl'
negative_source = source.replace('    let result = loan_read(table)',
                                 '    let captured = Record::Data(u8(29));\n    let result = loan_read(table)')
negative_source = negative_source.replace('                    continue(position + usize(1));',
                                          """                    let previous = loan_write(captured) { |slot|
                        replace(slot, Record::Blank)
                    };
                    previous;
                    continue(position + usize(1));""")
assert source != negative_source
negative.write_text(negative_source)
log = [f'{binary} {binary_hash}']
for case in (positive, negative):
    parts = []
    for mode, arguments in [('CHECK', ('--check',)), ('C17', ())]:
        run = subprocess.run([str(binary), *arguments, str(case)], timeout=20, capture_output=True)
        (out / f'{case.stem}.{mode}.stdout').write_bytes(run.stdout)
        (out / f'{case.stem}.{mode}.stderr').write_bytes(run.stderr)
        parts.append(f'{mode}={run.returncode}/{len(run.stdout)}B {run.stderr.decode().strip()}')
    sentinel = out / f'{case.stem}.named'
    sentinel.write_bytes(b'preserved original output\n')
    before = sentinel.stat()
    emitted = subprocess.run([str(binary), '--emit-c17-to', str(sentinel), str(case)],
                             timeout=20, capture_output=True)
    (out / f'{case.stem}.named.stdout').write_bytes(emitted.stdout)
    (out / f'{case.stem}.named.stderr').write_bytes(emitted.stderr)
    if run.returncode == 0:
        content = out / f'{case.stem}.c'
        content.write_bytes(run.stdout)
        parts.append(f'named={emitted.returncode} byte_equal={sentinel.read_bytes() == run.stdout}')
        for opt in ('-O0', '-O2'):
            exe = out / f'{case.stem}-{opt[1:]}'
            cc = subprocess.run(['gcc', '-std=c17', '-pedantic-errors', '-Wall', '-Wextra',
                                 '-Werror', opt, str(content), '-o', str(exe)],
                                timeout=20, capture_output=True)
            (out / f'{exe.name}.build.stderr').write_bytes(cc.stderr)
            if cc.returncode == 0:
                native = subprocess.run([str(exe)], timeout=10, capture_output=True)
                (out / f'{exe.name}.native.stdout').write_bytes(native.stdout)
                (out / f'{exe.name}.native.stderr').write_bytes(native.stderr)
                parts.append(f'gcc/{opt}={cc.returncode}/{native.returncode}')
            else:
                parts.append(f'gcc/{opt}={cc.returncode} {cc.stderr.decode().strip()}')
    else:
        missing = out / f'{case.stem}.absent'
        missing_result = subprocess.run([str(binary), '--emit-c17-to', str(missing), str(case)],
                                        timeout=20, capture_output=True)
        (out / f'{case.stem}.absent.stdout').write_bytes(missing_result.stdout)
        (out / f'{case.stem}.absent.stderr').write_bytes(missing_result.stderr)
        after = sentinel.stat()
        retained = (before.st_ino, before.st_mtime_ns) == (after.st_ino, after.st_mtime_ns)
        parts.append(f'named={emitted.returncode}/{len(emitted.stdout)}B preserved={retained and sentinel.read_bytes() == b"preserved original output\\n"} absent={missing_result.returncode}/{len(missing_result.stdout)}B absent_exists={missing.exists()}')
    log.append(f'{case.name} {case.stat().st_size}B {hashlib.sha256(case.read_bytes()).hexdigest()} | ' + ' | '.join(parts))
assert hashlib.sha256(binary.read_bytes()).hexdigest() == binary_hash
(out / 'summary.txt').write_text('\n'.join(log) + '\n')
print('\n'.join(log))
