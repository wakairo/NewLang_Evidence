"""Check that a lexical Copy before the inner Return is neither skipped nor hoisted."""
from pathlib import Path
import sys,re,subprocess,json,tempfile
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p/'source/tests/p2143'))
from field_branches import passive
d=p/'final/copy-siblings'
d.mkdir()
expected=json.loads((p/'first/oracle.json').read_text())
def run(label,cmd):
    r=subprocess.run(cmd,capture_output=True)
    (d/(label+'.stdout')).write_bytes(r.stdout)
    (d/(label+'.stderr')).write_bytes(r.stderr)
    (d/(label+'.json')).write_text(json.dumps(dict(command=[str(i) for i in cmd],status=r.returncode))+'\n')
    return r
for row in expected:
    if '-unrendered-' not in row['name']:continue
    case=row['name'].replace('unrendered','bound')
    source=d/(case+'.nl')
    text=(p/'first'/(row['name']+'.nl')).read_text()
    source.write_text(text.replace('{ return unit; }','{ let saved = cell@neighbour; saved; { return unit; } }').replace('    previous;', '    let forwarded = previous;\n    forwarded;'))
    for k,cc in (('base',p/'baseline-newlangc'),('result',p/'build/newlangc')):
        checked=run(case+k+'-check',[cc,'--check',source])
        assert checked.returncode==0 and not checked.stderr and not checked.stdout,checked
        emitted=run(case+k+'-stdout',[cc,source])
        if k=='base':
            assert emitted.returncode==4 and not emitted.stdout and b'V1-BACKEND-UNSUPPORTED' in emitted.stderr,emitted
        else:
            assert emitted.returncode==0 and not emitted.stderr and emitted.stdout,emitted
    out=d/(case+'.c')
    named=run(case+'-named',[cc,'--emit-c17-to',out,source])
    assert named.returncode==0 and not named.stdout and not named.stderr and out.read_bytes()==emitted.stdout,named
    probe=run(case+'-owned',[p/'build/p718_public_probe',source])
    assert probe.returncode==0,probe
    ev=json.loads(probe.stdout)
    assert [e['change'] for e in ev['streams'][1-row['normal']]['events']]==[False]
    oracle=dict(normal_arm=row['normal'],taken=row['taken'],index=0,initial=[43,219],old=43,normal_post=[173,219],terminal_store=None)
    code=passive(out.read_text(),ev,oracle)
    base=ev['base']
    early=re.search(rf'^            const uint8_t (nl_local_\d+) = nl_local_{base}\.f1;$',code,re.M)
    late=re.search(rf'^    const uint8_t (nl_local_\d+) = nl_local_{ev["binding"]};$',code,re.M)
    assert early and late,code
    for m,val,phase in [(late,43,3),(early,219,2)]:
        code=code[:m.end()]+f'\n    if ({m[1]} != {val}) exit(92);\n    steps += {phase};'+code[m.end():]
    marker=re.search(r'    nl_fn_\d+\(\);',code)
    code='static unsigned steps;\n'+code[:marker.end()]+f'\n    if (steps != {2 if row["returned"] else 3}) exit(93);'+code[marker.end():]
    obs=d/(case+'.observed.c')
    obs.write_text(code)
    with tempfile.TemporaryDirectory() as tmp:
        for path in (out,obs):
            for host in ('gcc','clang'):
                for opt in ('-O0','-O2'):
                    name=path.stem+'-'+host+opt
                    build=run(name+'-build',[host,'-std=c17','-pedantic-errors','-Wall','-Wextra','-Werror',opt,path,'-o',tmp+'/case'])
                    assert build.returncode==0,build
                    guest=run(name+'-native',[tmp+'/case'])
                    assert guest.returncode==0 and not guest.stdout and not guest.stderr, guest
    print(case,'pre-Return read',row['returned'],'post-IF forwarded old',not row['returned'],'PASS',flush=True)
