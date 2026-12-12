from pathlib import Path
import json,subprocess as sp,hashlib,re,tempfile,sys
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
oracle=json.loads((root/'first/oracle.json').read_text())
out=root/'raw'/sys.argv[1]
out.mkdir()
def fmt(label,names):
    return 'printf("'+label+(' %ju'*len(names))+'\\n", '+', '.join('(uintmax_t)('+x+')' for x in names)+');'
def prep(n):
    case=oracle[n]['expect']
    d=out/n; d.mkdir()
    raw=(root/'raw/gate0'/n/'c17.stdout').read_bytes()
    code=raw.decode()
    (d/'exact.c').write_bytes(raw)
    edits=[]; expect=[]
    def add(at,label,names,values):
        assert len(names)==len(values)
        expect.append(' '.join([label]+list(map(str,values))))
        edits.append((at,'\n    '+fmt(label,names)+'\n'))
    def expand(args):
        return [arg+'.f'+str(i) for arg in args for i in range(2)]
    def flatten(pairs):
        return [v for pair in pairs for v in pair]
    callee=re.search(r'static nl_type_\d+ nl_fn_\d+\(([^)]+)\)\n\{',code)
    formal=re.findall(r'nl_local_\d+',callee[1])
    ret=re.search(r'^    return (nl_local_\d+);',code,re.M)
    end=code.index('    return;')
    store,=list(re.finditer(r'\*(nl_local_\d+) = nl_incoming_(\d+);',code))
    ptr,site=store.groups()
    base,idx=re.search(r'\*const '+ptr+r' = &(nl_local_\d+).f(\d+);',code).groups()
    assert int(idx)==case['change'][0] and base==ret[1]
    if n!='one-control':
        assert base==formal[case['selected']]
        actual=re.findall(r'const nl_type_\d+ (nl_actual_\d+_\d) = nl_local_\d+;',code)
        assert len(actual)==2
        add(code.index('    const nl_type_',code.index(actual[-1])), 'actual',expand(actual),flatten(case['actuals']))
        add(callee.end(),'entry',expand(formal)+['&'+formal[0]+' != &'+formal[1]],flatten(case['actuals'])+[1])
    add(store.end(),'change',[idx,'nl_replace_old_'+site,'*'+ptr],case['change'])
    locals_=lambda start,stop: re.findall(r'^    const (?:uint8_t|size_t) (nl_local_\d+) = ',code[start:stop],re.M)
    if n!='one-control':
        post=case['actuals'][:]
        post[case['selected']]=case['returned']
        add(ret.start(),'post',expand(formal)+locals_(store.end(),ret.start()),flatten(post)+[case['change'][1]]*2+case['untouched'])
        result_values=case['returned']+flatten(case['caller_originals'])
    else:
        add(ret.start(),'post',expand([ret[1]])+locals_(store.end(),ret.start()),case['returned']+[194,194])
        result_values=[203,71,194,71]
    locals_main=locals_(ret.end(),end)
    receivers=re.findall(r'const nl_type_\d+ (nl_local_\d+) = nl_(?:product|call)_\d+;',code)
    assert len(receivers)>=2
    add(end,'caller',locals_main+['&'+n+' != &'+receivers[-1] for n in receivers[:-1]],result_values+[1]*(len(receivers)-1))
    for at,ins in sorted(edits,reverse=True): code=code[:at]+ins+code[at:]
    (d/'observed.c').write_text('#include <stdio.h>\n'+code)
    (d/'expect').write_text('\n'.join(expect)+'\n')
    return d
def run(d,cc,opt,form):
    tag=f'{cc}-{opt}-{form}'
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'native'
        args=[cc,'-std=c17','-pedantic-errors','-Wall','-Wextra','-Werror','-'+opt,str(d/(form+'.c')),'-o',str(exe)]
        build=sp.run(args,capture_output=True)
        (d/(tag+'.compile')).write_bytes(build.stdout+build.stderr)
        assert build.returncode==0 and not build.stderr,(d,tag,build.stderr)
        proc=sp.run([exe],capture_output=True)
        (d/(tag+'.stdout')).write_bytes(proc.stdout)
        (d/(tag+'.stderr')).write_bytes(proc.stderr)
        info=dict(command=args,run=[str(exe)],sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),build=build.returncode,exit=proc.returncode)
        (d/(tag+'.json')).write_text(json.dumps(info)+'\n')
        expected=(d/'expect').read_bytes() if form=='observed' else b''
        assert proc.returncode==0 and not proc.stderr and proc.stdout==expected,(d,tag,proc.stdout,expected)
        return tag
dirs=[prep(n) for n,r in oracle.items() if isinstance(r['expect'],dict)]
with ThreadPoolExecutor(3) as pool:
    tasks=[pool.submit(run,d,cc,opt,f) for d in dirs for cc in ('gcc','clang') for opt in ('O0','O2') for f in ('exact','observed')]
    print('strict native passed',len([t.result() for t in tasks]))
