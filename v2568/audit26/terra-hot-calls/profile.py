"""Summarize hot callees and call sites without printing symbols or source text."""
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys

root = Path(__file__).resolve().parent

def read_trace(path):
    return Counter({(int(f, 16),int(address, 16)):int(count)
                    for f,address,count in (line.split() for line in path.read_text().splitlines())})

def position_lookup(binary, addresses):
    ordered = sorted(set(addresses))
    args = ["addr2line", "-f", "-e", str(binary), *(hex(a) for a in ordered)]
    lines = subprocess.check_output(args, text=True).splitlines()
    assert len(lines) == 2*len(ordered)
    return dict(zip(ordered, zip(lines[::2], lines[1::2])))

def source_line(path, location):
    matched = re.search(r":(\d+)(?: \(discriminator \d+\))?$",location)
    return int(matched[1]) if matched and Path(location[:matched.start()]).name==path.name else 0

def features(lines):
    return {"scalar_eq":sum(bool(re.search(r"(?<![!<>=])(?:==|!=)(?![=])",s)) for s in lines),
            "scalar_order":sum(bool(re.search(r" (?:<|<=|>|>=) ",s)) for s in lines),
            "indexed_load":sum(bool(re.search(r"(?:\.data\[|\.elements\[|\*\([^;]*(?:\.data|\.elements))",s)) for s in lines),
            "loops":sum(bool(re.search(r"\b(?:for|while)\s*\(|\bnl_loop_(?:begin|head)",s)) for s in lines),
            "copy_lib":sum(bool(re.search(r"\b(?:memcpy|memmove)\(",s)) for s in lines),
            "assert":sum("NewLang: assertion failed" in s for s in lines)}

def definition_at(path, lines, point, name):
    if not point:
        return 0,0,{}
    signature = re.compile(r"\b"+re.escape(name.split(".")[0])+r"\(")
    start = next((j for j in range(point-1,max(-1,point-10),-1) if signature.search(lines[j])),point-1)
    brace, began = 0,False
    for end in range(start,len(lines)):
        text = lines[end].partition("//")[0]
        brace += text.count("{")-text.count("}")
        began = began or "{" in text
        if began and brace==0:
            return start+1,end+1,features(lines[start:end+1])
    return 0,0,{}

def report(mode, trial, language):
    d=root/f"p-{mode}-{trial}"
    source=d/"port.c" if language=="pank" else root/f"case-{trial}"/"unit.c"
    binary=d/f"count-{language}"
    lines=source.read_text().splitlines()
    small,large=(read_trace(d/f"run-{language}-{size}.profile") for size in ("small","large"))
    totals=(sum(small.values()),sum(large.values()))
    counts=json.loads((d/"result.json").read_text())[language]
    assert totals==(counts["small"]["calls"],counts["large"]["calls"])
    small_callees,large_callees=(Counter() for _ in range(2))
    for trace,group in ((small,small_callees),(large,large_callees)):
        for (fn,_),count in trace.items():
            group[fn]+=count
    increase=large_callees-small_callees
    top = increase.most_common(5)
    sites = large-small
    hottest = [(fn,site) for fn,_ in top for (target,site),_ in sites.most_common()
               if target==fn][:20]
    addresses=position_lookup(binary,[*(a for a,_ in top), *(site-1 for _,site in hottest)])
    print(mode,trial,language,totals,"net+",totals[1]-totals[0])
    private_symbols=[]
    for rank, (fn,delta) in enumerate(top,1):
        name,location=addresses[fn]
        point=source_line(source,location)
        start,end,shape=definition_at(source,lines,point,name)
        profile=[]
        for i,((target,call),site_delta) in enumerate([r for r in sites.most_common() if r[0][0]==fn][:4],1):
            caller,where=addresses.get(call-1,("",""))
            line=source_line(source,where)
            if line:
                profile.append((i,small[target,call],large[target,call],features(lines[max(0,line-4):line+2])))
        private_symbols.append({"rank":rank,"name":name,"definition":[start,end],"point":point,
                                "callsites": [addresses.get(call-1) for target,call in hottest if target==fn]})
        print("callee",rank,"small",small_callees[fn],"large",large_callees[fn],"share",
              round(100*delta/(totals[1]-totals[0]),3),"generated_body_shape",shape,"site_shapes",profile)
    (d/f"mapped-{language}-private.json").write_text(json.dumps(private_symbols,indent=2)+"\n")

if __name__=="__main__":
    report(sys.argv[1],int(sys.argv[2]),sys.argv[3])
