from hashlib import sha256
from pathlib import Path
from subprocess import run
from time import perf_counter_ns
import os

base=Path('/workspace/scratch/cycle7-p-integrated-return-loop')
compare=Path('/workspace/scratch/cycle7-p-fallback-comparison')
logs=Path(__file__).resolve().parent
work=logs/'migrated-native'
work.mkdir(exist_ok=True)
trace=base/'tests/p2429/trace.c'
variants={
    'allocated_node_semantic': ('access', 'q, stable', {0:'A1 F1',1:'N1'}),
    'two_heap_semantic': ('tail_r', 'q, stable_t', {0:'A1 A2 F2 F1',1:'N1',2:'A1 N2 F1'}),
    'live_tail_handoff': ('root_r', 'tail_ptr, stable_t', {0:'A1 A2 F2 F1',1:'N1',2:'A1 N2 F1'}),
}


def completed(args, **options):
    start=perf_counter_ns()
    proc=run(args, capture_output=True, text=True, timeout=30, **options)
    assert proc.returncode==0 and not proc.stderr, proc
    return proc.stdout,perf_counter_ns()-start


print('input\tcompiler\thost\topt\tfailure\ttrace\tnative_ns\tgenerated_sha256')
for fixture,(symbol,arguments,expected) in variants.items():
    source=base/'tests/fixtures'/f'{fixture}.nl'
    text=source.read_text()
    marker=f'let {symbol} = ref_from_ptr(read, {arguments});'
    assert text.count(marker)==1
    end=text.index(';',text.index(marker))+1
    value_checked=work/f'{fixture}-assert-payload.nl'
    value_checked.write_text(text[:end]+f'\n                let observed_payload = read({symbol}@payload);\n                assert(observed_payload == u8(2));'+text[end:])
    for candidate in (source, value_checked):
        for name,root in (('reference',base),('comparison',compare)):
            exe=root/'build-gcc/newlangc'
            assert completed([exe,'--check',candidate])[0]==''
            code=work/f'{candidate.stem}-{name}.c'
            assert completed([exe,'--emit-c17-to',code,candidate])[0]==''
            checksum=sha256(code.read_bytes()).hexdigest()
            for host in ('gcc-14','clang-23'):
                for opt in ('-O0','-O2'):
                    out=work/f'{code.stem}-{host}{opt}'
                    completed([host,'-std=c17','-Wall','-Wextra','-Wpedantic','-Werror',opt,
                               '-fno-builtin-malloc','-fno-builtin-free',code,trace,
                               '-Wl,--wrap=malloc,--wrap=free','-o',out])
                    for failed,wanted in expected.items():
                        env=dict(os.environ,P2429_FAIL=str(failed),P2429_LATER='0')
                        stdout,result=completed([out],env=env)
                        actual=stdout.strip()
                        assert actual==wanted,(name,candidate,host,opt,failed,actual,wanted)
                        print(candidate.stem,name,host,opt,failed,actual,result,checksum,sep='\t',flush=True)
