"""使う所の確認（参照・移動・渡し）を、clangの構文木から数える。
使い方: sites.py ファイル 関数,関数,... -- clangの引数"""
import json,subprocess,sys
i=sys.argv.index("--"); path,names=sys.argv[1],sys.argv[2].split(","); extra=sys.argv[i+1:]
r=subprocess.run(["clang","-fsyntax-only","-w",*extra,"-Xclang","-ast-dump=json",path],capture_output=True,text=True)
if r.returncode: sys.exit(r.stderr[:2000])
tree=json.loads(r.stdout)
kids=lambda n:[k for k in n.get("inner",[]) if k]
ptr=lambda n:"(*)" not in n.get("type",{}).get("qualType","") and n.get("type",{}).get("desugaredQualType",n.get("type",{}).get("qualType","")).rstrip(" const").endswith("*")
def strip(n):
    while n["kind"] in("ImplicitCastExpr","ParenExpr","CStyleCastExpr") and kids(n): n=kids(n)[-1]
    return n
def constant(n):
    n=strip(n)
    if n["kind"]=="ConditionalOperator": return all(constant(k) for k in kids(n)[1:])
    return n["kind"] in("StringLiteral","IntegerLiteral","GNUNullExpr","PredefinedExpr")
def callee(n):
    c=strip(kids(n)[0]); return c.get("referencedDecl",{}).get("name","?")
line=[0]; out=[]
def place(n):
    for w in(n.get("range",{}).get("begin",{}),n.get("loc",{})):
        w=w.get("expansionLoc",w)
        if "line" in w: line[0]=w["line"]; return
def errno(n): return strip(kids(n)[0])["kind"]=="CallExpr" and callee(strip(kids(n)[0]))=="__errno_location"
def walk(n,f):
    if n["kind"]=="UnaryExprOrTypeTraitExpr": return  # sizeof の中は動かない
    place(n); k=n["kind"]; ks=kids(n)
    if k=="ArraySubscriptExpr" or (k=="UnaryOperator" and n["opcode"]=="*" and not errno(n)): out.append((f,line[0],"参照",""))
    elif k=="MemberExpr" and n.get("isArrow"): out.append((f,line[0],"->",n.get("name","")))
    elif ptr(n) and (k in("BinaryOperator","CompoundAssignOperator") and n["opcode"] in("+","-","+=","-=") or k=="UnaryOperator" and n["opcode"] in("++","--")): out.append((f,line[0],"移動",n["opcode"]))
    elif k=="CallExpr":
        for a in ks[1:]:
            if ptr(a) and not constant(a): out.append((f,line[0],"渡し",callee(n)))
    for c in ks: walk(c,f)
seen=set()
def top(n):
    if n["kind"]=="FunctionDecl":
        place(n)
        if n.get("name") in names and any(k["kind"]=="CompoundStmt" for k in kids(n)): seen.add(n["name"]); walk(n,n["name"])
for n in kids(tree): top(n)
assert seen==set(names),set(names)-seen
for o in out: print(*o,sep="\t")
