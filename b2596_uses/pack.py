"""Keep the records and the swaps that matter from the result files of swap.py. usage: pack.py OUT.json.gz in.json ..."""
import sys,json,gzip
o={}
for f in sys.argv[2:]:
    for k,v in json.load(open(f)).items():
        if not v: continue
        e=o.setdefault(k,{"record":v["record"],"functions":v["functions"],"swaps":[]})
        e["swaps"]+=[[r["f"],r["kind"],r["up"],r["again"],r["miss"],r.get("only_today"),r["today"]] for r in v["rows"]]
gzip.open(sys.argv[1],"wt").write(json.dumps(o,ensure_ascii=False))
