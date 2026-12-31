"""Observe independent positives, purpose rejections and all failure masks."""
from pathlib import Path
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

built, side, inputs, trace, clang, out = sys.argv[1:]
built,inputs,trace,clang,out=map(lambda x:Path(x).resolve(),(built,inputs,trace,clang,out))
compiler=built/('build-'+side)/'newlangc'
out.mkdir()
plans=json.loads((inputs/'plan.json').read_text())
err=re.compile(rb'error(?:\([^\n]*?\))?\[([^\]\n]+)\]')
def run(folder,label,args,mask=0):
    p=subprocess.run(args,env=dict(os.environ,LC_ALL='C',F31_FAIL=str(mask)),
                     capture_output=True,timeout=60)
    (folder/(label+'.stdout')).write_bytes(p.stdout)
    (folder/(label+'.stderr')).write_bytes(p.stderr)
    m=err.search(p.stderr)
    return p,m[1].decode() if m else '-'
def measure(pair):
    name,plan=pair
    source=inputs/(name+'.nl');folder=out/name;folder.mkdir()
    c=folder/'library.c';h=folder/'library.h'
    files=[c,h] if plan['entry']!='main' else [c]
    for f in files:f.write_bytes(b'F32 keep output\n')
    old={f:f.stat() for f in files}
    check,dc=run(folder,'check',[compiler,'--check',source])
    entry='--emit-c-library' if len(files)==2 else '--emit-c17-to'
    dest=c.with_suffix('') if len(files)==2 else c
    emit,de=run(folder,'emit',[compiler,entry,dest,source])
    protected='-'
    if emit.returncode:
        missing=folder/'absent'
        p,code=run(folder,'absent',[compiler,entry,missing if len(files)==2 else missing.with_suffix('.c'),source])
        protected=(p.returncode==emit.returncode and code==de and not p.stdout and not emit.stdout and
                   not missing.with_suffix('.c').exists() and not missing.with_suffix('.h').exists() and
                   all(f.read_bytes()==b'F32 keep output\n' and old[f].st_ino==f.stat().st_ino and
                       old[f].st_mtime_ns==f.stat().st_mtime_ns for f in files))
        assert protected
    runs=[]
    if not emit.returncode and plan['returns']:
        caller=folder/'caller.c'
        caller.write_text('#include "library.h"\n#include <stdio.h>\n'
                          'int main(int argc, char **argv) { if(argc!=2)return 2;'
                          ' printf("R%u", (unsigned)pick(argv[1][0]==\'1\'?1:7)); return 0; }\n')
        for mode,cc,flags in [('gcc','gcc-14',[]),('clang',clang,[]),
              ('san','gcc-14',['-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-pie','-no-pie'])]:
            exe=folder/mode
            cp,_=run(folder,mode+'-build',[cc,'-std=c17','-Wall','-Wextra','-Werror','-Wpedantic','-O2',
                       *flags,c,caller,trace,'-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',exe])
            if cp.returncode:runs.append('build-'+str(cp.returncode));continue
            good=total=0
            for arg in ('1','7'):
                for mask in plan['masks']:
                    events=[]
                    if plan['entry']=='producer':
                        for site in (1,2):
                            events.append(f'{"N" if mask & (1<<(site-1)) else "A"}{site}:1')
                        events.extend(f'F{site}' for site in (1,2) if not mask & (1<<(site-1)))
                        events.append(f'{"N" if mask & 4 else "A"}3:1')
                        if not mask & 4:events.append('F3')
                        value=plan['returns'][str(mask)]
                    else:
                        sites=(1,) if plan['entry']=='early' else (1,2)
                        for site in sites:
                            events.append(f'{"N" if mask & (1<<(site-1)) else "A"}{site}:1')
                        order=(1,) if plan['entry']=='early' else ((2,1) if arg=='1' else (1,2))
                        events.extend(f'F{site}' for site in order if not mask & (1<<(site-1)))
                        value=plan['returns']['left' if arg=='1' else 'right']
                        selected=1 if plan['entry']=='early' or arg=='1' else 2
                        if not(plan['entry']=='early' and arg=='1') and mask & (1<<(selected-1)):value=0
                    events.append(f'R{value}')
                    execution,_=run(folder,f'{mode}-{arg}-{mask}',[exe,arg],mask)
                    total+=1;good+=(execution.returncode==0 and not execution.stderr and execution.stdout.split()==
                                   ' '.join(events).encode().split())
            runs.append(f'{good}/{total}')
    return (name,plan['purpose'],check.returncode,dc,emit.returncode,de,protected,*((runs or ['-']*3)))
print('case\tpurpose\tcheck\tcheck_code\temit\temit_code\tprotected\tgcc\tclang\tsan')
with ThreadPoolExecutor(max_workers=3) as pool:
    for row in pool.map(measure,plans.items()):print(*row,sep='\t',flush=True)
