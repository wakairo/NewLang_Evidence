"""Confirm the effective C tokens agree for the two affected translation units."""
import hashlib
from pathlib import Path
import re
import shlex
import subprocess

root = Path.cwd()
pattern = re.compile(r'''(?:u8|L|U|u)?"(?:[^"\\]|\\.)*"|(?:L|U|u)?'(?:[^'\\]|\\.)*'|[A-Za-z_][A-Za-z0-9_]*|(?:[0-9]|\.[0-9])(?:[eEpP][+-]|\.?[A-Za-z0-9_])*|>>=|<<=|\.\.\.|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||[+*/%&|^=-]=|[^\s]''')
for unit in ['src/control.c', 'src/semantic_check.c']:
    hashes = []
    for source, build in [('compiler','build'),('current','build-current')]:
        options = {}
        for line in (root / build / 'CMakeFiles/newlang_semantic.dir/flags.make').read_text().splitlines():
            key, sep, value = line.partition(' = ')
            if sep:
                options[key] = shlex.split(value)
        text = subprocess.check_output(['gcc-14','-E','-P',*options['C_DEFINES'],
                                        *options['C_INCLUDES'],*options['C_FLAGS'],unit],
                                       cwd=root / source,text=True)
        tokens = pattern.findall(text)
        hashes.append(hashlib.sha256('\0'.join(tokens).encode()).hexdigest())
    print(unit, *hashes)
    assert hashes[0] == hashes[1], unit
