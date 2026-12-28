"""mem.py COMPILER FILE...: seconds and largest MB of the check and of writing the C, one after another. extern(c) gets an empty header."""
import sys,os,subprocess,pathlib,tempfile
for f in map(pathlib.Path,sys.argv[2:]):
    t=f.read_text(); ext='extern(c)' in t; r=[]
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d)/'e.h').write_text('')
        for c in(['--check'],['--emit-c-library','lib',*(['--c-header','e.h'] if ext else [])] if ext or 'export(c)' in t else ['--emit-c17-to','o.c']):
            p=subprocess.Popen([sys.argv[1],*c,str(f.resolve())],cwd=d,stderr=subprocess.DEVNULL); _,s,u=os.wait4(p.pid,0); p.returncode=0; r.append(f'exit {s>>8}, {u.ru_utime+u.ru_stime:.1f} s, {u.ru_maxrss/1024:.0f} MB')
    print(f'| {f.stem} | '+' | '.join(r)+' |',flush=True)
