from pathlib import Path
import json,hashlib,re,subprocess as sp,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent
out=root/'final'
def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def git(*args):return sp.check_output(['git','-C',root/'source',*args],text=True).strip()
head,tree,base=(out/'identity').read_text().split()
assert base=='74495b25eb81b834631cc7f1d031f574be5e12c5'
assert git('show','-s','--format=%H %T %P','HEAD')==' '.join([head,tree,base])
assert not git('status','--porcelain')
assert git('diff','--binary','--full-index',base,head)==(out/'candidate.diff').read_text().strip()
assert sha(root/'first/oracle.json')=='a8cd6f015e0c1a31ca2d04619edb93e0ef9aedfdda118199e56e6160f70cddc8'
assert sha(root/'baseline/measure/results.json')=='2f63088432449841b3246e2ddd4ff84245403b4718d8ccc8625aab181c17d330'
assert sha(root/'baseline-newlangc')==(root/'baseline/bin.sha256').read_text().split()[0]
rows=json.loads((root/'first/oracle.json').read_text())
assert len(rows)==18
reports={}
for version in ['baseline','iteration','final','final/address-gate','final/undefined-gate']:
    good=bad=gaps=0
    folder=root/version/'measure'
    stats=json.loads((folder/'results.json').read_text())
    for row in rows:
        case=row['name']
        source=root/'first'/(case+'.nl')
        assert sha(source)==row['sha256'] and len(source.read_bytes())==row['bytes']
        rc=3 if 'reject' in row else 0
        cli=4 if version=='baseline' and ('-deep-' in case or '-unrendered-' in case) else rc
        expected={'check':rc,'named':cli,'new':cli,'stdout':cli}
        if not rc:expected['owned']=0
        assert {k:v['code'] for k,v in stats[case].items()}==expected
        for k,code in expected.items():
            rec=stats[case][k]
            assert sha(folder/case/(k+'.stdout'))==rec['digest']
            if code:
                assert rec['stdout']==0 and (row.get('reject') or 'V1-BACKEND-UNSUPPORTED') in rec['stderr']
            else:
                assert not rec['stderr']
        if not rc:
            ev=json.loads((folder/case/'owned.stdout').read_text())
            assert ev['normal']==row['normal'] and ev['index']==row['index'] and ev['return_node'] and ev['binding']
            assert [s['changes'] for s in ev['streams']]==[int(i==row['normal']) for i in range(2)]+[1]
            assert ev['old']==row['init'][row['index']] and ev['current']==(181 if '-deep-' in case else 173)
            assert sha(folder/case/'owned.stdout')==sha(root/'baseline/measure'/case/'owned.stdout')
            if '-direct-' in case or '-reached-' in case:
                assert sha(folder/case/'stdout.stdout')==sha(root/'baseline/measure'/case/'stdout.stdout')
        if cli:
            assert (folder/case/'output.c').read_bytes()==b'ORIGINAL\n' and not (folder/case/'absent.c').exists()
        else:
            assert sha(folder/case/'stdout.stdout')==sha(folder/case/'output.c')==sha(folder/case/'absent.c')
        good+=cli==0; gaps+=cli==4; bad+=cli==3
    reports[version]=dict(success=good,C17_gaps=gaps,check_refusals=bad)
    if (root/version/'native.json').exists():
        native=json.loads((root/version/'native.json').read_text())
        assert len(native)==8*good
        assert all(r['guest']==r['compile']==0 and not r['guest_out'] and not r['guest_err'] for r in native)
        reports[version]['GCC_Clang_O0_O2_plain_observed']=len(native)
for src in (out/'copy-siblings').glob('*.nl'):
    assert len(list(src.parent.glob(src.stem+'*-native.json')))==8
assert len(list((out/'copy-siblings').glob('*.nl')))==4 and (out/'extra.log').read_text().count('PASS')==4
assert (out/'edges-first.log').read_text().count('=closed')==32
assert (out/'format.log').read_text().strip()=='clang-format pass'
reg=(out/'local.log').read_text()
assert reg.strip().endswith('PASS') and reg.count('zero_partial_C=PASS recovery=PASS')==4
assert (out/'named-full.log').read_text().count('recovery=PASS')==6
assert (out/'named.log').read_text().count('recovery PASS')==4
sweeps={phase:list(map(int,re.findall(phase+r'(\d+)',reg))) for phase in ('registration OOM rollback ','actual CHECK OOM rollback ','normal driver fail-at-N positions=')}
assert all(len(v)==4 for v in sweeps.values())
ctest={}
for name in ['address','undefined','normal']:
    suite=ET.parse(out/(name+'.xml')).getroot()
    tests=suite.findall('testcase')
    inventory=out/('normal-inventory.json' if name=='normal' else name+'-selected.json')
    assert len(tests)==int(suite.get('tests'))==(1502 if name=='normal' else 20)
    assert {n.get('name') for n in tests} == {n['name'] for n in json.loads(inventory.read_text())['tests']}
    assert all(int(suite.get(t))==0 for t in ('disabled','failures','skipped'))
    assert all(t.get('status')=='run' and t.find('failure') is None for t in tests)
    ctest[name]=dict(passed=len(tests),seconds=int(suite.get('time')),listing_sha256=sha(inventory),xml_sha256=sha(out/(name+'.xml')))
print(json.dumps(dict(issue=2218,trial=17,owner='P6',head=head,tree=tree,parent=base,paths=git('diff','--name-only',base,head).splitlines(),diff_bytes=(out/'candidate.diff').stat().st_size,diff_sha256=sha(out/'candidate.diff'),gates=reports,extra_bound_native=32,oom=sweeps,ctest=ctest),indent=2))
