import runpy,subprocess,sys,re,os
M=runpy.run_path('/home/user/NewLang_Compiler/tests/p2525/relations.py')
def v(K,t):
    q=subprocess.run([K,'--check','/dev/stdin'],input=t,capture_output=True,text=True); return None if not q.returncode else q.stderr.split('\n')[0][11:150]
for form in M['cases']():
    for n,t,c in form:
        g=v(sys.argv[1],t); m=v(sys.argv[2],t) if len(sys.argv)>2 else ''
        k=g and re.search(r'\[(.*?)\]',g)[1]
        print('ok ' if k==c else 'XXX',n,'|',c,'|',g,'| main:',m and re.search(r'\[(.*?)\]',m)[1])
