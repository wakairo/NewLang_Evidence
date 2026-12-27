import sys; sys.argv=['x','/tmp/b/r3']
exec(open('/tmp/w/r/cases.py').read().split("if __name__")[0])
for k,v in B.items():
    if 'usize(99)' in v:
        open('z.nl','w').write(v.replace('usize(99)','usize(0)')); r=subprocess.run([F,'--check','z.nl'],capture_output=True,text=True); print(k,r.returncode,r.stderr[:150].strip())
