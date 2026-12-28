import os,time,subprocess
for p in ['B35','B16','N32']:
  for i in range(3):
    o=[]
    for b in ('/tmp/nmain2','/tmp/nmrg','/tmp/nmrg2'):
      q=subprocess.Popen([b,'--check',f'/tmp/orig/{p}.nl'],stdout=-3,stderr=-3); _,s,r=os.wait4(q.pid,0); o.append('%.1f'%(r.ru_utime+r.ru_stime))
    print(p,*o,flush=True)
