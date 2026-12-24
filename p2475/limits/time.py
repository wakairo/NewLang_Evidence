import subprocess,time,sys,re
s=open('/home/user/NewLang_Compiler/tests/p2475/conditional_insert.nl').read()
cut=s.index('fn main()'); head=s[:cut]; main=s[cut:]
def t(b,x):
    open('/tmp/ct.nl','w').write(x); best=9e9
    for _ in range(3):
        a=time.time(); r=subprocess.run([f'/home/user/w/{b}/newlangc','--check','/tmp/ct.nl'],capture_output=True,text=True); best=min(best,time.time()-a)
    return round(best*1000),r.returncode,re.findall(r'\[.*?\]',r.stderr)[:1]
print('main len',len(main),'head',len(head))
def funcs(k):   # k functions, each a whole conditional-insert program; main calls them
    return head+''.join(main.replace('fn main()',f'fn part{i}()') for i in range(k))+'fn main() -> unit { '+' '.join(f'part{i}();' for i in range(k))+' unit }\n'
def plain(k):   # no selected link: the same without the choice, so that joined worlds suffice
    m=re.sub(r'if \(pick\) \{\s*loan_read\(shared\) \{ \|stable\| insert_after\(node, head, stable\) \}\s*\} else \{\s*unit\s*\};','loan_read(shared) { |stable| insert_after(node, head, stable) };',main); assert m!=main
    return head+''.join(m.replace('fn main()',f'fn part{i}()') for i in range(k))+'fn main() -> unit { '+' '.join(f'part{i}();' for i in range(k))+' unit }\n'
for name,g in(('plain',plain),('paths',funcs)):
    for k in (1,2,3,4,6,8):
        x=g(k); print(name,k,len(x),[ (b,)+t(b,x) for b in sys.argv[1:]],flush=True)
