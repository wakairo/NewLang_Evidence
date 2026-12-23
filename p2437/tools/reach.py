import runpy,subprocess,pathlib,sys,re
m=runpy.run_path('/home/user/NewLang_Compiler/tests/p2437/run.py'); d=pathlib.Path('/tmp/w/reach'); d.mkdir(exist_ok=True)
def c(b,f):
    r=subprocess.run([b,str(f)],capture_output=True,text=True); g=re.search(r':(\d+:\d+)-[^\[]*\[([A-Z0-9-]+)',r.stderr) or re.search(r'()\[([A-Z0-9-]+)',r.stderr)
    return 'OK' if not r.returncode else f'{g[2]} {g[1]}' if g else str(r.returncode)
print('| case | main 151ddf83 | this version |\n|---|---|---|')
for kind in('NEGATIVE','UNSUPPORTED','POSITIVE'):
    for n,t in m[kind].items():
        t=t if isinstance(t,str) else t[0]; f=d/(n+'.nl'); f.write_text(t); print(f"| {kind.lower()} {n} | {c('/tmp/w/newlangc.base',f)} | {c('/tmp/w/n4/newlangc',f)} |")
