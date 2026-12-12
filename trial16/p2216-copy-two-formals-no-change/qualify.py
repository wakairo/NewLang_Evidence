from pathlib import Path
import hashlib, json, subprocess as sp, xml.etree.ElementTree as ET
p=Path(__file__).resolve().parent
first,raw=p/'first',p/'raw'
repo=p/'source'
base='3cd9606a49e28e779a3a4db5c5f0aca4f7d4c25f'
tree='1f34aa6a34d95cd168282d2f8503695338bf31f7'
assert sp.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()==base
assert sp.check_output(['git','rev-parse','HEAD^{tree}'],cwd=repo,text=True).strip()==tree
assert not sp.check_output(['git','status','--porcelain'],cwd=repo)
assert sp.run(['sha256sum','-c','SHA256SUMS'],cwd=first,capture_output=True).returncode==0
oracle=json.loads((first/'oracle.json').read_text())
assert len(oracle)==21
names={n for n in oracle if n.startswith('formal')}
assert len(names)==16
for mode in ['gate0','address-gate','undefined-gate']:
    rows=json.loads((raw/mode/'results.json').read_text())
    assert set(rows)==set(oracle)
    for n in names|{'one-control'}:
        assert rows[n][0]==[0,0,0,0,0],(mode,n,rows[n][0])
        d=raw/mode/n
        c=(d/'c17.stdout').read_bytes()
        assert c and c==(d/'named/keep.c').read_bytes()==(d/'named/new.c').read_bytes()
    for n in {'nominal0','nominal1','escape0','escape1'}:
        assert rows[n][0]==[3,3,3,3]
        code='P8-EXIT-DEPENDENCY' if n.startswith('escape') else 'P3-TYPE-MISMATCH'
        d=raw/mode/n
        assert code.encode() in (d/'check.stderr').read_bytes()
        assert all(not (d/(m+'.stdout')).read_bytes() for m in ['check','c17','existing','absent'])
        assert (d/'named/keep.c').read_bytes()==b'/* saved original */\n'
        assert not (d/'named/new.c').exists()
for n in names:
    d=raw/'owned'
    assert (d/(n+'.status')).read_text()=='0\n'
    assert (d/(n+'.stdout')).read_bytes().startswith(b'owned PASS')
    assert not (d/(n+'.stderr')).read_bytes()
for n in names|{'one-control'}:
    d=raw/'native'/n
    expected=(d/'expect').read_bytes()
    for cc in ('gcc','clang'):
        for opt in ('O0','O2'):
            for form in ('exact','observed'):
                key=f'{cc}-{opt}-{form}'
                v=json.loads((d/(key+'.json')).read_text())
                assert v['build']==v['exit']==0 and not (d/(key+'.stderr')).read_bytes()
                assert (d/(key+'.stdout')).read_bytes()==(b'' if form=='exact' else expected)
for mode in ('build','address','undefined'):
    log=(raw/(mode+'-faults')/'run.log').read_text()
    assert log.count('registration OOM rollback ')==4
    assert log.count('actual CHECK OOM rollback ')==4
    assert log.count('zero_partial_C=PASS recovery=PASS')==4
    assert '100% tests passed, 0 tests failed out of 5' in log
    t=ET.parse(raw/(mode+'-faults')/'regression.xml').getroot()
    assert int(t.attrib['tests'])==5 and int(t.attrib.get('failures','0'))==int(t.attrib.get('errors','0'))==0
    assert log.count('rejection phase=registration status=1 rollback=PASS artifact=NULL')==4
assert (raw/'native.log').read_text().strip()=='strict native passed 136'
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
report={
  'base':base,'tree':tree,'current_spec':'Draft17.49','production_changes':0,
  'first_inputs':21,'first_shasums_sha256':sha(first/'SHA256SUMS'),
  'oracle_sha256':sha(first/'oracle.json'),
  'positive':16,'negative':4,'existing_control':1,
  'normal_gate_sha256':sha(raw/'gate0/results.json'),
  'sanitizer_gate_sha256':{m:sha(raw/m/'results.json') for m in ['address-gate','undefined-gate']},
  'owned_count':len(names),'owned_sha256':sha(raw/'owned.log'),
  'strict_native':136,'native_sha256':sha(raw/'native.log'),
  'selected_ctest':{'normal':5,'asan_lsan':5,'ubsan':5},
  'rollback_sweeps':{m:4 for m in ['normal','asan_lsan','ubsan']},
  'full_ctest':'not_run',
  'source_status':sp.check_output(['git','status','--porcelain'],cwd=repo,text=True),
}
out=p/'final'
out.mkdir(exist_ok=True)
(out/'qualification.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report,sort_keys=True))
