"""Compile only semantic_check.c with GCC branch counters and relink the Release objects."""
from pathlib import Path
import shlex
import subprocess
import sys

root=Path.cwd()
build=Path(sys.argv[1]).resolve(strict=True)
source=Path(sys.argv[2]).resolve(strict=True)
directory=Path(sys.argv[3]).resolve()
directory.mkdir()
flags={}
for line in (build/'CMakeFiles/newlang_semantic.dir/flags.make').read_text().splitlines():
    if ' = ' in line:
        key,value=line.split(' = ',1)
        flags[key]=shlex.split(value)
obj=directory/'semantic_check.o'
command=['gcc-14',*flags['C_DEFINES'],*flags['C_INCLUDES'],*flags['C_FLAGS'],
         '-O0','--coverage','-c',str(source/'src/semantic_check.c'),'-o',str(obj)]
subprocess.run(command,check=True,cwd=build)
link=shlex.split((build/'CMakeFiles/newlangc.dir/link.txt').read_text())
link=[x for x in link if not x.startswith('-Wl,--dependency-file=')]
link[link.index('newlangc')]=str(directory/'newlangc')
link.insert(link.index('libnewlang_checked_c_node.a'),str(obj))
link.append('--coverage')
subprocess.run(link,check=True,cwd=build)
(directory/'build.txt').write_text(shlex.join(command)+'\n'+shlex.join(link)+'\n')
