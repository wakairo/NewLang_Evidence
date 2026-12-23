import subprocess,os,re,time,json
b='/tmp/h2/hb'; env=dict(os.environ); base=dict(env); n=base.pop('CHF'); t=time.time(); W=os.environ['W']; part=os.environ['PART']
L=json.loads(subprocess.check_output(['ctest','--test-dir',b,'--show-only=json-v1'],env=base))['tests']; num={x['name']:i for i,x in enumerate(L,1)}
H={l.split()[0] for l in open('/tmp/h2/heavy.txt')}; R=[x for x in json.load(open('/tmp/h2/reach.json'))[n] if not re.match('p694_named|p1544_native',x)]
S=[x for x in R if part=='all' or (x in H)==(part=='heavy')]
c=subprocess.run(['ctest','--test-dir',b,'-j',W,'--stop-on-failure','-I','0,0,0,'+','.join(str(num[x]) for x in S)],env=env,capture_output=True,text=True)
h=re.findall(r'(\S+) \.+\s*\*\*\*(\w+)',c.stdout); print('RESULT',part,len(S),'tests',h[:3] or 'NONE',re.findall(r'\d+% tests passed.*',c.stdout),round(time.time()-t))
