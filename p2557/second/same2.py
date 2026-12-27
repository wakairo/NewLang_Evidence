exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'same.py')).read().split("if __name__")[0].replace("same=a == b","same=a == b, codes=[(x[2].split('[')+[''])[1].split(']')[0] for x in (a, b)]"))
import collections
if __name__ == "__main__":
    Z = []
    for f in SETS:
        for i, line in enumerate(open(f)):
            d = json.loads(line)
            if "source" in d: Z.append((os.path.basename(f).removesuffix(".jsonl"), i, d["source"]))
    with Pool(4) as p, open(OUT, "w") as o:
        R = []
        for r in p.imap_unordered(one, Z, 4): o.write(json.dumps(r) + "\n"); R.append(r)
    table(R)
    print(collections.Counter((r['exit'],r['new_exit'],*r['codes']) for r in R if not r['same']))
