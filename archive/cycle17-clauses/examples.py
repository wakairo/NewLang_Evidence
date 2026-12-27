#!/usr/bin/env python3
"""examples.py SPEC NEWLANGC: every example of the specification that is a whole program or whole declarations, given to --check as it stands."""
import re
import subprocess
import sys
import tempfile
s = open(sys.argv[1]).read().split('\n'); sec, i = '', 0
while i < len(s):
    if re.match('#+ ', s[i]): sec = s[i].strip('# ')
    if s[i].startswith('```'):
        j = i + 1
        while not s[j].startswith('```'): j += 1
        t = '\n'.join(s[i + 1:j])
        if s[i][3:] == 'newlang' and 'fn ' in t and '...' not in t:
            with tempfile.NamedTemporaryFile('w', suffix='.nl') as f:
                f.write(t + '\n'); f.flush(); q = subprocess.run([sys.argv[2], '--check', f.name], capture_output=True, text=True)
            print(f'| {i + 1} | {sec} | ' + ('accepted' if not q.returncode else q.stderr.split('\n')[0].split(': ', 1)[1]) + ' |')
        i = j
    i += 1
