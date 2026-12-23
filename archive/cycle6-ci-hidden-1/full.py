# full.py ID: run the registered tests of the families whose inputs changed
import sys,json,subprocess,re,os
i=int(sys.argv[1]); r=json.load(open('/tmp/hf/pick.json'))[i-1]
fam=sorted({re.search(r'tests/(p\d+|\w+)/',f)[1] for f in r['ex']}); print(i,r['file'],r['line'],r['kind'],fam,flush=True)
env=dict(os.environ,CHF=str(i))
names='|'.join(fam)
c=subprocess.run(['ctest','--test-dir','/tmp/hf/hb','-j2','--output-on-failure','-R',f'^({names})_'],env=env,capture_output=True,text=True)
print(i,'FULL',re.findall(r'(\S+) \.+\*\*\*(\w+)',c.stdout),c.stdout[-160:].replace('\n',' '))
extra=[n for n in('p1123_01-stutter-less_oom.unit','p1738_guarded_scoped_helper_rollback.unit','p2391_composed_exact_grants.integration','p9_exit.unit')]
c=subprocess.run(['ctest','--test-dir','/tmp/hf/hb','-j2','-R','^('+'|'.join(map(re.escape,extra))+')$'],env=env,capture_output=True,text=True)
print(i,'SAN-tests',re.findall(r'(\S+) \.+\*\*\*(\w+)',c.stdout))
