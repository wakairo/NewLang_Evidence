import sys,types,re,pathlib,runpy,tempfile
base=pathlib.Path('/tmp/t35/old');out=pathlib.Path('/tmp/t35/oldcases');out.mkdir(exist_ok=True)
R=[]
class P: returncode=0;stderr=b'';
def inv(*a):
    p=P();a=[str(x) for x in a]
    o,i=(int(a[2]),int(a[3])) if len(a)==4 and a[2].isdigit() else (0,0)
    p.stdout=b'' if CUR!='p2045' else b'%d,%d,%d,%d,1'%(o+1,i,o,o*10+i+1); return p
def emit(c,f,t,*a): R.append((CUR,pathlib.Path(f).name,'ok',t)); (pathlib.Path(f)/'input.nl').write_text(t); return b'x'
def refused(c,f,t,d): R.append((CUR,pathlib.Path(f).name,d,t))
for CUR in('p2045','p2050','p2058'):
    s=(base/CUR/'run.py').read_text()
    g={'__file__':str(base/CUR/'run.py'),'__name__':'m'}
    exec(compile(s,CUR,'exec'),g)
    g.update(emit=emit,invoke=inv,native=lambda*a:None,passive=lambda*a:b'',observed=lambda*a:b'',refused=refused)
    try:g['main']('c','p','f','h','s')
    except AssertionError as e:print(CUR,'stopped at line',e.__traceback__.tb_next.tb_lineno if e.__traceback__.tb_next else '?')
for c,n,k,t in R:
    new=re.sub(r'array_element\((\w+(?:\(\d+\))?),',r'element(array_span(\1),',t)
    (out/f'{c}.{n}.nl').write_text(new); (out/f'{c}.{n}.old').write_text(t)
open(out/'list.tsv','w').write(''.join(f'{c}\t{n}\t{k}\n' for c,n,k,t in R));print(len(R))
