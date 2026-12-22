import sys; sys.argv=['x','','','0','0']
exec(open('/tmp/ev/f/fuzz.py').read().split("if __name__")[0])
def j(s):
    p=f'/tmp/ev/f/z{s}.nl'; open(p,'w').write(src(G(s).make())); q=subprocess.run(['/tmp/ns/newlangc',p],capture_output=True,text=True); os.remove(p)
    return s,q.returncode,('Sanitizer' in q.stderr or 'runtime error' in q.stderr)
with ThreadPoolExecutor(4) as ex: R=list(ex.map(j,range(0,400)))
print(collections.Counter(r[1:] for r in R))
