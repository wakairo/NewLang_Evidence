from pathlib import Path
import json, subprocess as sp, hashlib
p=Path(__file__).resolve().parent
oracle=json.loads((p/'first/oracle.json').read_text())
out=p/'raw'/'owned'
out.mkdir(exist_ok=True)
for name,info in oracle.items():
    if not name.startswith('formal'):continue
    a=info['expect']
    cmd=[str(p/'verify_owned'),str(p/'first'/(name+'.nl')),str(a['selected']),str(a['change'][0]),*[str(v) for pair in a['actuals'] for v in pair],str(a['change'][2])]
    r=sp.run(cmd,capture_output=True)
    (out/(name+'.command')).write_text(' '.join(cmd)+'\n')
    (out/(name+'.stdout')).write_bytes(r.stdout)
    (out/(name+'.stderr')).write_bytes(r.stderr)
    (out/(name+'.status')).write_text(str(r.returncode)+'\n')
    print(name,r.returncode,r.stdout.decode().strip(),r.stderr.decode().strip())
    assert r.returncode==0 and not r.stderr and r.stdout.startswith(b'owned PASS')
print('owned 16 PASS')
