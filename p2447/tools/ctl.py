import runpy,subprocess
m=runpy.run_path('/home/user/NewLang_Compiler/tests/p2447/run.py')
for n,(t,c) in m['REJECTED'].items():
    for w in (m['WRITE'],m['WRITE'].replace("store(", "let o = replace(")): t=t.replace(w,'')
    open('/tmp/w/ctl.nl','w').write(t+m['TAIL']); r=subprocess.run(['/tmp/w/n1','--check','/tmp/w/ctl.nl'],capture_output=True); print(n,r.returncode,r.stderr.decode()[-90:])
