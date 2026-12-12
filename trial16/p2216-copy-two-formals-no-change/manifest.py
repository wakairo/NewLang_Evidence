from pathlib import Path
import hashlib,json,sys
mode,root_arg=sys.argv[1:]
root=Path(root_arg)
manifest=root/'manifest.json'
items=[]
for path in sorted(root.rglob('*')):
    assert not path.is_symlink()
    if path.is_file() and path!=manifest:
        data=path.read_bytes()
        items.append(dict(path=path.relative_to(root).as_posix(),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
report=dict(owner='P6',issue=2216,base='3cd9606a49e28e779a3a4db5c5f0aca4f7d4c25f',tree='1f34aa6a34d95cd168282d2f8503695338bf31f7',result='NO CHANGE',members=items,files=len(items),bytes=sum(x['bytes'] for x in items))
if mode=='write':
    assert not manifest.exists()
    manifest.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
else:
    assert mode=='verify' and json.loads(manifest.read_text())==report
print('members',report['files'],'bytes',report['bytes'],'manifest_sha256',hashlib.sha256(manifest.read_bytes()).hexdigest())
