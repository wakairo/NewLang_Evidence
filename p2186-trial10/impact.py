"""Resolve the final CTest consumers and compiler dependencies mechanically."""
from pathlib import Path
import json
import re
import shlex
import subprocess

root=Path.cwd()
source=root/"source"
build=root/"release-final"
raw=root/"raw/release-06d8d85"
head=subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD","HEAD^{tree}"],text=True).splitlines()
changed=subprocess.check_output(["git","-C",str(source),"diff","--name-only","3be6dff9827cb25e33fb8e44f28c4a4bfb994ad2",head[0]],text=True).splitlines()
source_files={str(source/path):path for path in changed if path.endswith((".c",".h"))}
by_target={}
libraries={}

for target_dir in (build/"CMakeFiles").glob("*.dir"):
    name=target_dir.name.removesuffix(".dir")
    compiled=set()
    for dependency in target_dir.rglob("*.o.d"):
        text=dependency.read_text(errors="replace")
        compiled.update(source_files[path] for path in text.replace("\\\n"," ").split()
                        if path in source_files)
    link=target_dir/"link.txt"
    edges=set()
    if link.is_file():
        edges={part[3:-2] for cmd in link.read_text().splitlines()
               for value in shlex.split(cmd) for part in [Path(value).name]
               if re.fullmatch(r"lib\w+\.a",part) and part != f"lib{name}.a"}
    by_target[name]=compiled
    libraries[name]=edges

def dependencies(start):
    visited=set()
    pending=[start]
    result=set()
    while pending:
        name=pending.pop()
        if name in visited:
            continue
        visited.add(name)
        result.update(by_target.get(name,[]))
        pending.extend(libraries.get(name,[]))
    return sorted(result)

inventory=json.loads((raw/"ctest-inventory.json").read_text())["tests"]
matches=[]
for test in inventory:
    direct=[str(Path(arg).relative_to(source)) for arg in test.get("command",[])
            if Path(arg).is_relative_to(source) and str(Path(arg).relative_to(source)) in changed]
    targets={Path(arg).name: dependencies(Path(arg).name) for arg in test.get("command",[])
             if Path(arg).is_relative_to(build) and Path(arg).name in by_target}
    hit={name: files for name,files in targets.items() if files}
    if hit or direct:
        matches.append({"name":test["name"],"compiled":hit,"direct":direct})

(raw/"impact.json").write_text(json.dumps({
    "head":head[0],"tree":head[1],"changed_paths":changed,
    "compiled_direct_consumers":matches,
    "strategy":"All CTest registrations executed to include indirect driver imports and historical fixtures.",
    "full_inventory_tests":len(inventory)
},indent=2)+"\n")
print(len(changed),"paths,",len(matches),"direct or compiled test consumers,",len(inventory),"total CTest")
