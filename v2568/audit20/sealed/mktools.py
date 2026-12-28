import subprocess, pathlib
I = pathlib.Path('items'); M = pathlib.Path('mech')
def run(c): p = subprocess.run(c, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); return p.stdout.decode(errors='replace').rstrip()
for x in sorted(p.name for p in I.iterdir()):
    k = x[0]
    (M / f'{x}.pank.txt').write_text('# The compiler (all refusals that it finds)\n' + (run(f'mkdir -p /tmp/pk; cp items/{x}/shelf.nl /tmp/pk; cd /tmp/pk; /tmp/pank-m19 --errors=some --emit-c-library port shelf.nl') or 'accepted') + '\n\n# The examples of the author (gcc -O2, clang -O2, sanitizers)\n' + run(f'python3 gate20.py items/{x}/shelf.nl {k}') + '\n')
    s = run(f'./static.sh plain/{x}').replace('/home/user/a20/plain/' + x + '/', '')
    g = run(f'python3 gate20.py plain/{x}/shelf.c {k}')
    (M / f'{x}.static.txt').write_text(s + '\n\n# The examples of the author (gcc -O2, clang -O2, sanitizers)\n' + g + '\n')
    pr = M / f'{x}.prove'
    if pr.exists(): (M / f'{x}.formal.txt').write_text('# ./prove-all, with the contracts as they were\n' + '\n'.join(l for l in pr.read_text().splitlines() if not l.startswith('exit ')) + '\n\n# The examples of the author (gcc -O2, clang -O2, sanitizers)\n' + g + '\n')
