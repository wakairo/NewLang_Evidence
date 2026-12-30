import argparse
from pathlib import Path
import hashlib
import json
import subprocess
import sys

p=argparse.ArgumentParser(description="Reproduce the previous occupied-tag contract probe")
p.add_argument("fixed",type=lambda path:Path(path).resolve())
p.add_argument("reference",type=lambda path:Path(path).resolve())
p.add_argument("output",type=lambda path:Path(path).resolve())
a=p.parse_args()
old=a.fixed
a.output.mkdir()
sys.dont_write_bytecode = True
sys.path.insert(0,str(old))
from oracle import PUT,GET_KEY,GET_TAG,with_commands,expected,assert_trace
source=a.reference
assert hashlib.sha256(source.read_bytes()).hexdigest()=="d8732a265a9ad81d01fe64f2a1fce3813210c1a657088b536a8a61b9238a8d85"
case=with_commands("occupied-order", (PUT,1,3,11),(PUT,2,3,22),(GET_KEY,1,0,0),(GET_KEY,2,0,0),(GET_TAG,3,0,0))
result={}
for stage,args in (("before",(0,)),("after_a",(0,5,6))):
 f=Path(old)/"base.c" if stage=="before" else source
 exe=a.output/("occupied-"+stage)
 subprocess.run(["gcc-14","-std=c17","-O2","-pedantic-errors","-Wall","-Wextra","-Werror","-fno-builtin",
                 f,Path(old)/"check_driver.c","-Wl,--wrap=calloc,--wrap=free","-o",exe],check=True)
 result[stage]=[]
 for t in args:
    oracle=expected(stage,case,t)
    row=json.loads(subprocess.check_output([exe,str(t),case.commands.hex(),case.initial_output.hex()],text=True))
    assert row["status"]==oracle.status and row["results"]==oracle.results.hex() and row["outstanding"]==0
    assert_trace(oracle.trace,row["trace"])
    item=bytes.fromhex(row["results"])
    result[stage].append({"failure_allocation":t,"second_put_status":item[4],"key_1_lookup_status":item[8],
                          "key_2_lookup_status":item[12],"tag_3_lookup_key":item[17],"allocation_attempts":oracle.allocation_attempts})
print(json.dumps(result,indent=2))
