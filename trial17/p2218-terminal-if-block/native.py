from pathlib import Path
import sys,json,subprocess,tempfile,hashlib
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p/'source/tests/p2143'))
from field_branches import passive
dest=p/sys.argv[1]
cases=json.loads((p/'first/oracle.json').read_text())
result=[]
with tempfile.TemporaryDirectory() as tmp:
    for row in cases:
        name=row['name'];d=dest/'measure'/name
        if 'reject' in row or not (d/'absent.c').exists(): continue
        code=(d/'absent.c').read_text()
        ev=json.loads((d/'owned.stdout').read_text())
        assert [s['changes'] for s in ev['streams']]==[int(i==row['normal']) for i in range(2)]+[1]
        deep='-deep-' in name
        oracle=dict(normal_arm=row['normal'],taken=row['taken'],index=row['index'],initial=row['init'],old=67 if deep else 43,normal_post=[211,181] if deep else [173,219],terminal_store=None)
        observed=passive(code,ev,oracle)
        (d/'observed.c').write_text(observed)
        for cc in ('gcc','clang'):
            for opt in ('-O0','-O2'):
                for src in ['absent.c','observed.c']:
                    exe=tmp+'/guest'
                    cmd=[cc,'-std=c17','-pedantic-errors','-Wall','-Wextra','-Werror',opt,str(d/src),'-o',exe]
                    r=subprocess.run(cmd,capture_output=True);assert not r.returncode,r
                    g=subprocess.run([exe],capture_output=True)
                    result.append(dict(name=name,cmd=cmd,compile=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode(),guest=g.returncode,guest_out=g.stdout.decode(),guest_err=g.stderr.decode()))
                    assert not(g.returncode or g.stdout or g.stderr),g
        print(name,'ok',flush=True)
(dest/'native.json').write_text(json.dumps(result,indent=2)+'\n')
print(len(result))
