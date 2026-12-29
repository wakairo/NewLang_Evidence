"""Relink the exact Release build with only its CLI summary-entry mode changed."""
import pathlib
import shlex
import subprocess
import sys

build=pathlib.Path(sys.argv[1]).resolve(strict=True)
source=pathlib.Path(sys.argv[2]).resolve(strict=True)
mode=sys.argv[3]
out=pathlib.Path(sys.argv[4]).resolve()
out.mkdir()
target=build/'CMakeFiles/newlangc.dir'
flags={}
for row in (target/'flags.make').read_text().splitlines():
    if ' = ' in row:
        key, value=row.split(' = ',1)
        flags[key]=shlex.split(value)
flagset=[x for x in flags['C_DEFINES'] if not x.startswith('-DNL_SUMMARY_ENTRIES=')]
flagset.append('-DNL_SUMMARY_ENTRIES=ENTRIES_'+mode.upper())
obj=out/'main.o'
compile_cmd=['gcc-14',*flagset,*flags['C_INCLUDES'],*flags['C_FLAGS'],'-c',str(source/'src/main.c'),'-o',str(obj)]
subprocess.run(compile_cmd,cwd=build,check=True)
link=shlex.split((target/'link.txt').read_text())
link=[x for x in link if not x.startswith('-Wl,--dependency-file=')]
link[link.index('CMakeFiles/newlangc.dir/src/main.c.o')]=str(obj)
link[link.index('newlangc')]=str(out/'newlangc')
subprocess.run(link,cwd=build,check=True)
(out/'build.txt').write_text(shlex.join(compile_cmd)+'\n'+shlex.join(link)+'\n')
