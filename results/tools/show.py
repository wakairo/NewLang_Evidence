import json,sys
X=json.load(open('/home/user/r21/expected.json'))
for n,r in json.load(open(sys.argv[1]+'/results.json')).items():
    c=r['check'];print(n,c['rc'],c['s'],c['mb'],'emit',r.get('emit',{}).get('rc'),r.get('emit',{}).get('mb'),r.get('pass',''),X[n].get('line',''),X[n].get('error',''),'>>',c['out'][:260].replace('\n',' | '))
