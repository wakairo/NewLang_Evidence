import gzip, shlex, subprocess, sys
from pathlib import Path
root = Path.cwd()
side = sys.argv[1]
build = root / f'build-{side}'
overlay = root / f'observer-{side}'
(overlay / 'src').mkdir(parents=True)
source = overlay / 'src/semantic_check.c'
source.write_bytes((root / side / 'src/semantic_check.c').read_bytes())
with gzip.open(root / 'published-observer.patch.gz', 'rb') as patch:
    subprocess.run(['git','apply','--unsafe-paths','-'], cwd=overlay, input=patch.read(), check=True)
flags = {}
for line in (build / 'CMakeFiles/newlang_semantic.dir/flags.make').read_text().splitlines():
    key, sep, value = line.partition(' = ')
    if sep:
        flags[key] = shlex.split(value)
obj = overlay / 'semantic_check.o'
subprocess.run(['gcc-14', *flags['C_DEFINES'], *flags['C_INCLUDES'], *flags['C_FLAGS'],
                '-I', str(root / side / 'src'), '-c', str(source), '-o', str(obj)], check=True)
link = shlex.split((build / 'CMakeFiles/newlangc.dir/link.txt').read_text())
link = [arg for arg in link if not arg.startswith('-Wl,--dependency-file=')]
link[link.index('-o')+1] = str(overlay / 'newlangc')
link.insert(link.index('libnewlang_checked_c_node.a'), str(obj))
subprocess.run(link, cwd=build, check=True)
