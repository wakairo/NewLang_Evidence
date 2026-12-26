"""How often the code of each candidate changed. Prints numbers and dates only.
Usage: rate.py DIR_OF_CLONES. A commit counts if the library files differ after
comments and white space are removed, as in PICK.md of #2547. Merges do not count."""
import hashlib, re, subprocess, sys
LIB = {'jsmn': ['jsmn.c', 'jsmn.h'], 'heatshrink': ['heatshrink_encoder.c', 'heatshrink_decoder.c', 'heatshrink_encoder.h', 'heatshrink_decoder.h', 'heatshrink_common.h', 'heatshrink_config.h'],
       'inih': ['ini.c', 'ini.h'], 'picohttpparser': ['picohttpparser.c', 'picohttpparser.h'], 'minmea': ['minmea.c', 'minmea.h']}
def git(d, *a): return subprocess.run(['git', '-C', d, *a], capture_output=True).stdout.decode('latin1')
def code(d, c, files):
    t = '\n'.join(git(d, 'show', f'{c}:{f}') for f in files)
    t = re.sub(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|/\*.*?\*/|//[^\n]*', lambda m: m[0] if m[0][0] in '"\'' else ' ', t, flags=re.S)
    return re.sub(r'\s+', '', t)
for n, files in LIB.items():
    d = f'{sys.argv[1]}/{n}'; got = []
    for c in git(d, 'log', '--no-merges', '--format=%H %ad', '--date=short', '--', *files).split('\n'):
        if c:
            h, day = c.split()
            if code(d, h, files) != code(d, h + '^', files): got.append((day, h))
    y = lambda s: int(s[:4]) + int(s[5:7]) / 12
    first, last = got[-1][0], got[0][0]; span = y(last) - y(first)
    end = git(d, 'log', '-1', '--format=%ad', '--date=short').strip()
    print(f'{n}: {len(got)} changes, {first} to {last} ({span:.1f} years), {len(got)/span:.1f} a year; after the first 3 years {sum(y(g[0]) > y(first)+3 for g in got)}; eighth from the end {got[7][0]}; last commit of all {end}')
    if n == 'jsmn':
        eight = sorted(got[:8], key=lambda g: hashlib.sha256((g[1] + '2547').encode()).hexdigest())
        print('  the last eight, in the order of PICK.md:', ' '.join(f'{h[:7]}({day})' for day, h in eight))
