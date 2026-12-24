from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import run
from time import perf_counter_ns
import csv
import os
import re

base=Path('/workspace/scratch/cycle7-p-integrated-return-loop')
compare=Path('/workspace/scratch/cycle7-p-fallback-comparison')
logs=Path(__file__).resolve().parent
work=logs/'changed-native'
work.mkdir(exist_ok=True)
with (logs/'tracked-changes.tsv').open() as table:
    rows=[row for row in csv.DictReader(table,delimiter='\t') if
          row['reference_c17_rc']==row['comparison_c17_rc']=='0' and
          row['reference_c17_sha256']!=row['comparison_c17_sha256']]
assert len(rows)==12

def execute(args, **options):
    start=perf_counter_ns()
    p=run(args,capture_output=True,text=True,timeout=35,**options)
    duration=perf_counter_ns()-start
    assert p.returncode==0 and not p.stderr, p
    return p.stdout,duration

trace=base/'tests/p2429/trace.c'
print('input\thost\topt\tfailure\tstdout\treference_ns\tcomparison_ns',flush=True)
for index,row in enumerate(rows,1):
    source=base/row['source']
    c_files=[]
    for method,tree in (('reference',base),('comparison',compare)):
        bin=tree/'build-gcc/newlangc'
        assert execute([bin,'--check',source])[0]==''
        path=work/f'{index}-{method}.c'
        assert execute([bin,'--emit-c17-to',path,source])[0]==''
        assert sha256(path.read_bytes()).hexdigest()==row[f'{method}_c17_sha256']
        c_files.append(path)
    for host in ('gcc-14','clang-23'):
        for opt in ('-O0','-O2'):
            native=[]
            for c in c_files:
                out=work/f'{c.stem}-{host}{opt}'
                execute([host,'-std=c17','-Wall','-Wextra','-Wpedantic','-Werror',opt,
                         '-fno-builtin-malloc','-fno-builtin-free',c,trace,
                         '-Wl,--wrap=malloc,--wrap=free','-o',out])
                native.append(out)

            def scenario(fail):
                env=dict(os.environ,P2429_FAIL=str(fail),P2429_LATER='0')
                expected,before=execute([native[0]],env=env)
                actual,after=execute([native[1]],env=env)
                assert actual==expected,(source,host,opt,fail,expected,actual)
                requests=Counter(re.findall(r'\bA(\d+)\b',actual))
                releases=Counter(re.findall(r'\bF(\d+)\b',actual))
                assert requests==releases,(source,host,opt,fail,actual)
                print(row['source'],host,opt,fail,actual.strip().replace('\n','\\n'),before,after,sep='\t',flush=True)
                return max((int(request) for request in requests),default=0)

            count=scenario(0)
            for failed in range(1,count+1):
                scenario(failed)
