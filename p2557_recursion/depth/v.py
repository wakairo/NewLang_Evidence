import re,subprocess,sys,time,os
P=['fib','ack','even','tree','quicksort','parser']
def var(t,k):
    chk=re.compile(r'    if \((nl_depth_\d+) > NEWLANG_RECURSION_LIMIT\)\n        nl_recursion_limit\(\);\n')
    if k=='none': return chk.sub('',t)
    if k=='up': return t
    if k=='cold': return t.replace('static _Noreturn void nl_recursion_limit','__attribute__((cold,noinline)) static _Noreturn void nl_recursion_limit')
    if k in('down','downcold'):
        t=re.sub(r'enum \{ (nl_depth_\d+) = 0 \};',r'enum { \1 = NEWLANG_RECURSION_LIMIT + 1 };',t)
        t=re.sub(r'(nl_depth_\d+) \+ 1',r'\1 - 1',t)
        return chk.sub(r'    if (\1 == 0)\n        nl_recursion_limit();\n',t)
    if k in('site','sitedown'):
        # check in front of each call from inside the cycle
        t=chk.sub('',t); out=[]; inside=False
        for l in t.split('\n'):
            if re.match(r'static .*\(const unsigned nl_depth_\d+.*\)$',l): inside=True
            elif l.startswith('}'): inside=False
            m=re.search(r'\((nl_depth_\d+) \+ 1',l)
            if m and inside:
                ind=re.match(' *',l)[0]
                out.append(f'{ind}if ({m[1]} >= NEWLANG_RECURSION_LIMIT)\n{ind}    nl_recursion_limit();')
            out.append(l)
        t='\n'.join(out)
        if k=='sitedown':
            t=re.sub(r'enum \{ (nl_depth_\d+) = 0 \};',r'enum { \1 = NEWLANG_RECURSION_LIMIT + 1 };',t)
            t=re.sub(r'(nl_depth_\d+) \+ 1',r'\1 - 1',t)
            t=re.sub(r'if \((nl_depth_\d+) >= NEWLANG_RECURSION_LIMIT\)',r'if (\1 <= 1)',t)
        return t
K=['none','up','cold','down','site','sitedown']
if __name__=='__main__':
    for cc in sys.argv[1:]:
        c,*o=cc.split(',')
        print(cc,K,flush=True)
        for p in P:
            s=open(f'../cost/{p}.c').read(); r=[]
            for k in K:
                f=f'{p}-{k}.c'; open(f,'w').write(var(s,k)); subprocess.run([c,*o,'-std=c17','-w',f,'-o','x'],check=True)
                b=9
                for _ in range(5):
                    a=os.times().children_user; q=subprocess.run(['./x'],stdin=subprocess.DEVNULL); b=min(b,os.times().children_user-a)
                r.append(f'{b:.2f}'+('' if q.returncode==0 else f'!{q.returncode}'))
            print(f'{p:10}',*r,flush=True)
