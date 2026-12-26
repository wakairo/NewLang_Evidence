import json,random,sys
sys.path.insert(0,'/tmp/m/f'); import loopfuzz as L
with open('/tmp/m/sets2-loopfuzz.jsonl','w') as o:
    for i in range(6000): o.write(json.dumps({'source':L.G(random.Random(2545*1000003+i)).program()})+'\n')
