import re,subprocess,sys,os
from v import var,P
def v2(t,k):
    if k=='pass':   # depth is passed on and never read by a check
        return var(t,'none')
    if k=='nopass': # neither
        t=var(t,'none'); t=re.sub(r'const unsigned nl_depth_\d+, ','',t); return re.sub(r'\(nl_depth_\d+ \+ 1, ','(',t)
    if k=='last':
        t=re.sub(r'\((const unsigned nl_depth_\d+), (.*)\)(;?)$',r'(\2, \1)\3',t,flags=re.M)
        return re.sub(r'\((nl_depth_\d+ \+ 1), (.*)\);$',r'(\2, \1);',t,flags=re.M)
    if k=='expect': return re.sub(r'if \((nl_depth_\d+ > NEWLANG_RECURSION_LIMIT)\)',r'if (__builtin_expect(\1, 0))',t)
    if k in('frame','local'):
        t=re.sub(r'enum \{ (nl_depth_\d+) = 0 \};','',t)
        t=t.replace('const unsigned nl_depth_','const uintptr_t nl_depth_')
        out=[];inside=False
        for l in t.split('\n'):
            if re.match(r'static .*\(const uintptr_t nl_depth_\d+.*\)$',l): inside=True
            elif l.startswith('}'): inside=False
            l=re.sub(r'(nl_depth_\d+) \+ 1',r'\1' if inside else '(uintptr_t)__builtin_frame_address(0) - 1048576',l)
            out.append(l)
        t='\n'.join(out)
        if k=='frame': return re.sub(r'if \((nl_depth_\d+) > NEWLANG_RECURSION_LIMIT\)',r'if ((uintptr_t)__builtin_frame_address(0) < \1)',t)
        return re.sub(r'    if \((nl_depth_\d+) > NEWLANG_RECURSION_LIMIT\)\n        nl_recursion_limit\(\);',r'    {\n    char here; if ((uintptr_t)&here < \1)\n        nl_recursion_limit();\n    }',t)
    if k in('global','tls'):
        t=var(t,'none'); t=re.sub(r'const unsigned nl_depth_\d+, ','',t)
        t=re.sub(r'enum \{ (nl_depth_\d+) = 0 \};',('_Thread_local ' if k=='tls' else '')+'static unsigned nl_d;' if k=='global' else 'static _Thread_local unsigned nl_d;',t)
        return re.sub(r'^( *)(.*)\(nl_depth_\d+ \+ 1, (.*)$',r'\1if (++nl_d > NEWLANG_RECURSION_LIMIT) nl_recursion_limit();\n\1\2(\3\n\1--nl_d;',t,flags=re.M)
    return var(t,k)
K=['nopass','pass','up','last','expect','site','frame','local','global','tls']
if __name__=='__main__':
    for cc in sys.argv[1:]:
        c,*o=cc.split(',')
        print(cc,*K,flush=True)
        for p in ('fib','ack','even','tree'):
            s=open(f'../cost/{p}.c').read(); r=[]
            for k in K:
                f=f'{p}-{k}.c'; open(f,'w').write(v2(s,k)); subprocess.run([c,*o,'-std=c17','-w',f,'-o','x'],check=True)
                b=9
                for _ in range(7):
                    a=os.times().children_user; q=subprocess.run(['./x']); b=min(b,os.times().children_user-a)
                r.append(f'{b:.2f}'+('' if q.returncode==0 else f'!{q.returncode}'))
            print(f'{p:6}',*r,flush=True)
