"""get_gcc.py FOLDER: gcc-15 and gcc-16 of the Ubuntu toolchain test PPA (noble), unpacked into FOLDER and not installed."""
import gzip, hashlib, pathlib, re, subprocess, sys, urllib.request
B = 'https://ppa.launchpadcontent.net/ubuntu-toolchain-r/test/ubuntu/'
D = pathlib.Path(sys.argv[1]); D.mkdir(parents=True, exist_ok=True)
get = lambda p: urllib.request.urlopen(B + p).read()
P = {d['Package']: d for d in (dict(re.findall(r'^([\w-]+): (.*)$', s, re.M)) for s in gzip.decompress(get('dists/noble/main/binary-amd64/Packages.gz')).decode().split('\n\n')) if d}
for v in ('15', '16'):
    for n in (f'gcc-{v}', f'gcc-{v}-x86-64-linux-gnu', f'cpp-{v}', f'cpp-{v}-x86-64-linux-gnu', f'libgcc-{v}-dev'):
        b = get(P[n]['Filename']); assert hashlib.sha256(b).hexdigest() == P[n]['SHA256']
        (D / 'x.deb').write_bytes(b); subprocess.run(['dpkg', '-x', D / 'x.deb', D], check=True)
    print(subprocess.run([D / f'usr/bin/x86_64-linux-gnu-gcc-{v}', '--version'], capture_output=True, text=True, check=True).stdout.splitlines()[0])
