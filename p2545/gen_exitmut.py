import json,sys
sys.path[:0]=['/tmp/m/f/f2516','/tmp/m/f']; sys.argv=['x']
exec(open('/tmp/m/f/f2516/exitmut.py').read().split("if __name__=='__main__': exec")[0])
with open('/tmp/m/sets2-exitmut.jsonl','w') as o:
    for s in range(4_000_000,4_006_000): o.write(json.dumps({'source':loopmut.gen(s)})+'\n')
