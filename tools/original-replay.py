from pathlib import Path
import os
import resource
import subprocess
import sys

def main():
    generated, harness, out = [Path(arg).resolve() for arg in sys.argv[1:]]
    out.mkdir()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    for opt in ('O0', 'O2'):
        binary = out / opt
        command = ['gcc-14','-std=c17','-pedantic-errors','-Wall','-Wextra','-Werror',
                   '-'+opt,'-fno-builtin-malloc','-fno-builtin-free',generated,harness,
                   '-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',binary]
        subprocess.run(command, check=True)
        for fail in ('0', '1', '2', '3'):
            process = subprocess.run([binary], capture_output=True, 
                                     env=dict(os.environ,P2507_FAIL=fail), timeout=45)
            stem = out / (opt+'-'+fail)
            stem.with_suffix('.stdout').write_bytes(process.stdout)
            stem.with_suffix('.stderr').write_bytes(process.stderr)
            stem.with_suffix('.exit').write_text(str(process.returncode)+'\n')

if __name__ == '__main__':
    main()
