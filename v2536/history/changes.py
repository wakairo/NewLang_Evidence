"""関数の中身が変わったcommitを全部出す。使い方: changes.py 写し ref 関数 出力先 ファイル...   （ファイルは昔の名前も書く）
mergeでないcommitを、親と比べる。注釈と空白だけの差は blank と書く。"""
import re,subprocess,sys,pathlib,difflib
repo,ref,fn,out,*files=sys.argv[1:]; out=pathlib.Path(out); out.mkdir(parents=True,exist_ok=True)
git=lambda *a:subprocess.run(["git","-C",repo,*a],capture_output=True,text=True,errors="replace").stdout
def body(rev):
    for f in files:
        s=git("show",f"{rev}:{f}")
        for m in re.finditer(r"^(?!\s|#|/|\*)[^\n;]*\b"+fn+r"\s*\(",s,re.M):
            d=0; i=m.end()-1
            while i<len(s):                     # 仮引数の終わり
                d+=(s[i]=="(")-(s[i]==")"); i+=1
                if not d: break
            k=re.match(r"(?:\s|/\*.*?\*/|[^;{}()=]*;)*\{",s[i:],re.S)   # K&Rの宣言も許す
            if not k: continue
            j=s.find("\n}",i)
            st=s.rfind("\n\n",0,m.start())+2; st=max(st,s.rfind("}\n",0,m.start())+2,s.rfind("*/\n",0,m.start())+3)
            return s[st:j+2]
    return ""
flat=lambda t:re.sub(r"\s+","",re.sub(r"/\*.*?\*/","",t,flags=re.S))
revs=git("log","--since=2016-01-01","--no-merges","--format=%H","--full-history",ref,"--",*files).split(); seen=set(); n=0
for r in reversed(revs):
    a,b=body(r+"^"),body(r)
    if a==b or (flat(a),flat(b)) in seen: continue
    seen.add((flat(a),flat(b))); n+=1
    k="new" if not a else "gone" if not b else "blank" if flat(a)==flat(b) else "change"
    print(k,git("log","-1","--format=%h\t%cs\t%s",r).strip(),sep="\t")
    (out/f"{n:02}_{r[:10]}.diff").write_text("".join(difflib.unified_diff(a.splitlines(1),b.splitlines(1),"a","b",n=1000)))
