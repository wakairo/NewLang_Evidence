from pathlib import Path
import hashlib
import os
import subprocess

root = Path(__file__).resolve().parent
cases = root / 'minimal'
cases.mkdir(exist_ok=False)
common = """fn inspect(table: Array<Option<u8>,4>, offset: usize) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
        loop (cursor = offset) {
            if (cursor < len(window)) {
                let picked = match read(element(window, cursor)) {
                    Some(value) => { value }, None => { u8(79) }
                };
                break picked;
            } else {
                break u8(11);
            }
        }
    };
    let report = Option<u8>::Some(token);
    match report { Some(value) => { value }, None => { u8(101) } }
}
"""
driver = """
fn main() -> unit {
    let table = Array<Option<u8>,4>{Option<u8>::None, Option<u8>::Some(u8(47)), Option<u8>::None, Option<u8>::None};
    let present = inspect(table, usize(1));
    let missing = inspect(table, usize(0));
    let outside = inspect(table, usize(4));
    assert(present == u8(47));
    assert(missing == u8(79));
    assert(outside == u8(11));
    unit
}
"""
inside = common + driver
(cases / 'inside-loop.nl').write_text(inside)
(cases / 'inside-loop-definition.nl').write_text(common + '\nfn main() -> unit { unit }\n')
extracted = common.replace("""                let picked = match read(element(window, cursor)) {
                    Some(value) => { value }, None => { u8(79) }
                };""", '                let picked = select(read(element(window, cursor)));')
extracted = """fn select(packet: Option<u8>) -> u8 {
    match packet { Some(value) => { value }, None => { u8(79) } }
}

""" + extracted + driver
(cases / 'extracted-loop.nl').write_text(extracted)
no_loop = common.replace("""        loop (cursor = offset) {
            if (cursor < len(window)) {
                let picked = match read(element(window, cursor)) {
                    Some(value) => { value }, None => { u8(79) }
                };
                break picked;
            } else {
                break u8(11);
            }
        }""", """        if (offset < len(window)) {
            match read(element(window, offset)) {
                Some(value) => { value }, None => { u8(79) }
            }
        } else {
            u8(11)
        }""") + driver
(cases / 'no-loop.nl').write_text(no_loop)
after_loop = no_loop.replace("        if (offset < len(window)) {\n            match read(element(window, offset))", """        let cursor = loop (index = offset) {
            if (index < len(window)) { break index; }
            else { break len(window); }
        };
        if (cursor < len(window)) {
            match read(element(window, cursor))""")
(cases / 'after-loop.nl').write_text(after_loop)

for pin, path in {
    'candidate': '/workspace/scratch/p2349/build/newlangc',
    'baseline': '/workspace/scratch/p2343/build/newlangc',
}.items():
    out = cases / pin
    out.mkdir(exist_ok=False)
    log = [f'{path} {hashlib.sha256(Path(path).read_bytes()).hexdigest()}']
    for source in sorted(cases.glob('*.nl')):
        counts = []
        for step, options in [('check', ['--check']), ('c17', [])]:
            result = subprocess.run([path, *options, str(source)], capture_output=True, timeout=15)
            (out / f'{source.stem}.{step}.stdout').write_bytes(result.stdout)
            (out / f'{source.stem}.{step}.stderr').write_bytes(result.stderr)
            counts.append(f'{step}={result.returncode}/{len(result.stdout)}B {result.stderr.decode().strip()}')
        if result.returncode == 0:
            cfile = out / f'{source.stem}.c'
            cfile.write_bytes(result.stdout)
            for opt in ('-O0', '-O2'):
                exe = out / (source.stem + opt)
                built = subprocess.run(['gcc', '-std=c17', '-pedantic-errors', '-Wall',
                                        '-Wextra', '-Werror', opt, str(cfile), '-o', str(exe)],
                                       capture_output=True, timeout=15)
                exe.with_suffix('.build.stderr').write_bytes(built.stderr)
                if built.returncode == 0:
                    execution = subprocess.run([str(exe)], capture_output=True, timeout=5)
                    exe.with_suffix('.native.stdout').write_bytes(execution.stdout)
                    exe.with_suffix('.native.stderr').write_bytes(execution.stderr)
                    counts.append(f'gcc/{opt} {built.returncode}/{execution.returncode}')
                else:
                    counts.append(f'gcc/{opt} build {built.returncode}: {built.stderr.decode().strip()}')
        else:
            marker = b'untouched named output\n'
            sentinel = out / (source.stem + '.named')
            sentinel.write_bytes(marker)
            st = sentinel.stat()
            named = subprocess.run([path, '--emit-c17-to', str(sentinel), str(source)], capture_output=True, timeout=15)
            sentinel.with_suffix('.named.stderr').write_bytes(named.stderr)
            absent = out / (source.stem + '.absent')
            missing = subprocess.run([path, '--emit-c17-to', str(absent), str(source)], capture_output=True, timeout=15)
            absent.with_suffix('.absent.stderr').write_bytes(missing.stderr)
            assert sentinel.read_bytes() == marker
            assert (st.st_ino, st.st_mtime_ns) == (sentinel.stat().st_ino, sentinel.stat().st_mtime_ns)
            assert not absent.exists()
            counts.append(f'named={named.returncode} bytes+inode+mtime; absent={missing.returncode}')
        log.append(f'{source.stem} {source.stat().st_size}B {hashlib.sha256(source.read_bytes()).hexdigest()}: {" | ".join(counts)}')
    (out / 'summary.txt').write_text('\n'.join(log) + '\n')
    print('\n'.join(log))
