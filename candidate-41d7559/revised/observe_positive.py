import hashlib
import pathlib
import re
import subprocess

cases = {
    'scalar-then-field': ([(7,2,'nl_local_1','scalar',17,73),(28,6,'nl_local_5.f0','field',39,171)], (3,4,10,8,9), (17,73,39,171,226)),
    'field-then-scalar': ([(11,2,'nl_local_1.f0','field',39,171),(30,8,'nl_local_7','scalar',17,73)], (9,10,6,4,5), (17,73,39,171,226)),
    'unit-direct': ([(16,2,'nl_local_1.f0','field',39,171)], (10,8,9), (39,171,226)),
    'unit-bound': ([(19,2,'nl_local_1.f0','field',39,171)], (11,9,10), (39,171,226)),
    'replace-bound-control': ([(14,3,'nl_local_1.f0','field',39,171)], (8,6,7), (39,171,226)),
    'p-effectful-unit': ([(13,2,'nl_local_1.f0','field',39,77),(19,2,'nl_local_1.f0','field',77,171)], (9,7,8), (77,171,226)),
}

for case,(events,tail,values) in cases.items():
    folder=pathlib.Path('raw')/case
    emitted=folder/'emit.out'
    raw=emitted.read_bytes()
    c='#include <stdio.h>\n'+raw.decode()
    expected=[]
    for ordinal,ref,place,label,old,new in events:
        nlref=f'nl_local_{ref}'
        anchor=f'*{nlref} = nl_incoming_{ordinal};'
        assert c.count(anchor)==1
        assert c.count(f'uint8_t *const {nlref} = &{place};')==1
        trace=f'printf("{label} %u %u %u\\n", (unsigned)nl_replace_old_{ordinal}, (unsigned)*{nlref}, (unsigned)({nlref} == &{place}));'
        c=c.replace(anchor,anchor+'\n        '+trace,1)
        expected.append(f'{label} {old} {new} 1')
    assert c.count('\n    return;\n')==1
    args=', '.join(f'(unsigned)nl_local_{symbol}' for symbol in tail)
    fmt=' '.join(['%u']*len(tail))
    c=c.replace('\n    return;\n',f'\n    printf("{fmt}\\n", {args});\n    return;\n',1)
    expected.append(' '.join(map(str,values)))
    source=folder/'observer.c'
    source.write_text(c)
    binary=folder/'observer'
    flags=['cc','-std=c17','-Wall','-Wextra','-Werror','-pedantic-errors','-O0',str(source),'-o',str(binary)]
    built=subprocess.run(flags,capture_output=True,timeout=10)
    assert built.returncode==0 and not(built.stderr or built.stdout),built
    ran=subprocess.run([str(binary)],capture_output=True,timeout=10)
    (folder/'observed.out').write_bytes(ran.stdout)
    (folder/'observed.err').write_bytes(ran.stderr)
    (folder/'observed.exit').write_text(f'{ran.returncode}\n')
    assert ran.returncode==0 and not ran.stderr,ran
    assert ran.stdout.decode().splitlines()==expected, (case,expected,ran.stdout)
    assert hashlib.sha256(emitted.read_bytes()).digest()==hashlib.sha256(raw).digest()
    print(case,' / '.join(expected),hashlib.sha256(ran.stdout).hexdigest())
