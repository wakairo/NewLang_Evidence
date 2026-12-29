"""Verify the fixed tree delta, the actual CI merge tree, and every tracked .nl path."""
from hashlib import sha256
import argparse
import json
from pathlib import Path
import subprocess

p=argparse.ArgumentParser()
p.add_argument('checkout',type=Path)
p.add_argument('fixed')
p.add_argument('head')
p.add_argument('ci_merge')
a=p.parse_args()
ledger='ci/minimum/corpus.tsv'
def git(*args):
    return subprocess.check_output(['git','-C',str(a.checkout),*args])
def value(*args):
    return git(*args).decode().strip()
def files(ref):
    result={}
    for line in git('ls-tree','-z','-r',ref).split(b'\0'):
        if not line:
            continue
        meta,path=line.decode().split('\t',1)
        assert path not in result
        result[path]=meta.split(' ')
    return result
def table(data):
    rows={}
    for line in data.splitlines():
        path,code,diag=line.decode().split('\t')
        assert path not in rows and code in ('0','3','4') and ((code=='0')==(diag=='-'))
        rows[path]=(int(code),diag)
    return rows

old_files,new_files=files(a.fixed),files(a.head)
assert set(old_files)==set(new_files)
assert [p for p in new_files if old_files[p]!=new_files[p]]==[ledger]
assert old_files[ledger][:2]==new_files[ledger][:2]
old=git('show',f'{a.fixed}:{ledger}')
new=git('show',f'{a.head}:{ledger}')
old_rows,new_rows=table(old),table(new)
added=set(new_rows)-set(old_rows)
assert len(added)==8 and set(old_rows)<=set(new_rows)
assert all(old_rows[path]==new_rows[path] for path in old_rows)
assert b''.join(line for line in new.splitlines(keepends=True)
                if line.split(b'\t',1)[0].decode() not in added)==old
tracked=set(git('ls-files','-z','--','*.nl').decode().rstrip('\0').split('\0'))
assert tracked=={p for p in new_files if p.endswith('.nl')}==set(new_rows)
assert len(tracked)==3017
assert tracked-set(old_rows)==added
assert value('rev-parse','HEAD')==a.head
target_tree=value('rev-parse',f'{a.head}^{{tree}}')
assert value('rev-parse',f'{a.ci_merge}^{{tree}}')==target_tree
assert files(a.ci_merge)==new_files
parents=value('cat-file','-p',a.ci_merge).splitlines()
parents=[line.split()[1] for line in parents if line.startswith('parent ')]
assert len(parents)==2 and parents[1]==a.head
head_parents=[line.split()[1] for line in value('cat-file','-p',a.head).splitlines() if line.startswith('parent ')]
assert head_parents==[a.fixed]
checks={}
for path in sorted(added):
    data=git('show',f'{a.head}:{path}')
    assert git('show',f'{a.fixed}:{path}')==data
    checks[path]={'exit':new_rows[path][0],'first_error':new_rows[path][1],
                  'git_blob':new_files[path][2],'sha256':sha256(data).hexdigest()}
result={'fixed':a.fixed,'fixed_tree':value('rev-parse',f'{a.fixed}^{{tree}}'),
        'head':a.head,'head_tree':target_tree,'ci_merge':a.ci_merge,
        'ci_tree':target_tree,'ci_merge_parents':parents,
        'changed_paths':[ledger],'corpus_modes':{'fixed':old_files[ledger][0],'head':new_files[ledger][0]},
        'corpus_blobs':{'fixed':old_files[ledger][2],'head':new_files[ledger][2]},
        'registered_before':len(old_rows),'registered_after':len(new_rows),
        'tracked_inputs':len(tracked),'new_entries':checks}
print(json.dumps(result,indent=2))
