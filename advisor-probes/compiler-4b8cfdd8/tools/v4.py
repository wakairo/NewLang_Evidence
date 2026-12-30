import subprocess
def run(arm):
    b=f'/tmp/w/vaout/variants-04-{arm}/run-strict'
    cmds=[(0,0,5,10),(0,15,7,200),(5,0,15,0),(2,0,0,0),(2,15,0,0),(3,5,0,0),(3,7,0,0)]
    h=''.join(bytes(c).hex() for c in cmds)
    r=subprocess.run([b,'0',h,'00'*28],capture_output=True,text=True).stdout
    import json;o=bytes.fromhex(json.loads(r)['results']);print(arm,[tuple(o[i:i+4]) for i in range(0,28,4)])
run('C');run('Pank')
