"""確かめの費用: 生成Cと、そこから入口の確かめと隠れた引数を取り除いたCを比べる。 cost.py NEWLANGC DIR"""
import os,re,subprocess,sys
K,D=sys.argv[1:]
def strip(s):
    s=re.sub(r'    if \(\(uintptr_t\)__builtin_frame_address\(0\) < nl_stack\)\n        nl_recursion_limit\(\);\n','',s)
    s=s.replace('const uintptr_t nl_stack, ','').replace('const uintptr_t nl_stack)','void)').replace('nl_stack_end()','')
    s=s.replace('(nl_stack, ','(').replace('(nl_stack)','()').replace('    (void)nl_stack;\n','')
    return s
for c,o in(('gcc-14','-O2'),('clang','-O2'),('gcc-14','-O0'),('clang','-O0')):
    for p in('fib','ack','even','tree','quicksort','parser'):
        b=subprocess.run([K,f'{D}/{p}.nl'],capture_output=True,text=True,check=True).stdout; r=[]
        for t in(strip(b),b):
            open('q.c','w').write(t); subprocess.run([c,o,'-std=c17','-w','q.c','-o','q'],check=True); m=99
            for _ in range(9):
                a=os.times().children_user; e=subprocess.run(['./q']).returncode; assert e==0,(c,o,p,e); m=min(m,os.times().children_user-a)
            r.append(m)
        print(c,o,p,*(f'{x:.2f}' for x in r),f'{r[1]/r[0]:.2f}' if r[0]>.05 else '-',flush=True)
