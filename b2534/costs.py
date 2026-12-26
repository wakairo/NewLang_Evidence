import re,subprocess,json,os,sys
src=open('/tmp/w/p2533/cost.py').read().split('for cc in sys')[0]; g={};exec(src,g)
cc=sys.argv[1]
print('kind shape facts n | ms verdict bodies clones cloneMB sealMB clone% seal% bytes')
for kind in('sum','option'):
    for shape in('calls','ifs'):
      for facts in(0,8,24):
        for n in(1,2,4,8,16,32):
          b=None;s=g['prog'](n,facts,kind,shape)
          for _ in range(3):
            if os.path.exists('/tmp/w/o'):os.remove('/tmp/w/o')
            r=subprocess.run([cc,'--check','/dev/stdin'],input=s,capture_output=True,text=True,env={**os.environ,'NLM':'2','NLM_OUT':'/tmp/w/o'});o=json.load(open('/tmp/w/o'))
            if not b or o['total']<b['total']:b=o
          print(kind,shape,facts,n,'| %.1f'%(b['total']/2.3179e6),'ok' if not r.returncode else re.findall(r'\[(.*?)\]',r.stderr)[0],b['bodies'],b['clones'],'%.1f %.1f'%(b['clone_bytes']/1e6,b['seal_bytes']/1e6),'%d %d'%(100*b['clone_ticks']/b['total'],100*b['seal_ticks']/b['total']),len(s),flush=True)
