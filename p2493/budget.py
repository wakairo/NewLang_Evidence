# fillers: K extra body calls inside a program that closes; find threshold of host limit; the twin is refused everywhere
import runpy,subprocess,re,sys
R=runpy.run_path('/home/user/NewLang_Compiler/tests/p2493/run.py')
def fill(k):
    f="fn nop() -> unit { unit }\n"; body=''
    # 100 calls per block function
    f+="fn hundred() -> unit { "+"nop(); "*99+"nop() }\n"
    return f, "hundred(); "*(k//101)+"nop(); "*(k%101)
def prog(k,name='whole',rep=6):
    f,b=fill(k); return R['program'](2,R['FUNCTIONS']+f,R['called']('whole',rep)+b+'\n'+(R['called'](name) if name!='whole' else ''),R['FOLLOW'],1)
def chk(t,b='b1'):
    open('/tmp/bu.nl','w').write(t); r=subprocess.run([f'/home/user/w/{b}/newlangc','--check','/tmp/bu.nl'],capture_output=True,text=True); return r.returncode,re.findall(r'\((\w+)\)\[(.*?)\]',r.stderr)
print(chk(prog(0)),chk(prog(0,'half')))
lo,hi=0,4096
while hi-lo>1:
    m=(lo+hi)//2
    if chk(prog(m))[0]==0: lo=m
    else: hi=m
for k in (lo-1,lo,lo+1,lo+2): print(k,chk(prog(k)),chk(prog(k,'half')),chk(prog(k),'m9'))
