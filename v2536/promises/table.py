"""RULES.md の1、2、4の表。引数なし"""
import collections,pathlib
H=pathlib.Path(__file__).parent
# 題材 関数 種類 仮引数（r=read w=write の ref/span、v=値）
D=[l.split() for l in """z12 fputc 文書 vw
z24 read 文書 vw
z24 gz_fd 本体 r
z24 gz_start 本体 w
z24 gz_would_block 本体 w
z24 gz_failed 本体 w
z24 gz_at_end 本体 w
269 mbrtowc 文書 wrw
269 mbs_restart 本体 w
269 iswprint 文書 v
269 wcwidth 文書 v
269 iscntrl 文書 v
269 isprint 文書 v""".split("\n")]
def cell(p,kind,args):
    ref="r" in args or "w" in args
    if p in(3,4) and not ref: return "空"
    if p==2: return "機械" if "r" in args else "空"
    if p==6: return "空"  # bool の write の範囲は13個のどこにも無い
    return kind
# 題材 入口 呼ぶ所の数 writeの範囲 Cの型のwriteと一覧
E=[("z12","write_table",4,0,1),("z24","gz_load",3,1,1),("269","mbs_nwidth_core",1,0,1),("269","mbs_safe_nwidth_core",1,1,1),("269","mbs_encode_core",1,1,1)]
n=collections.Counter()
print("関数",*range(1,7),sep="\t")
seen=set()
for t,f,k,a in D:
    c=[cell(p,k,a) for p in range(1,7)]; print(f"{t} {f}",*c,sep="\t"); assert f not in seen; seen.add(f)
    for x in c: n[t,x]+=1; n["計",x]+=1
def sites(t,k): return sum(l.split("\t")[2]!="->" for l in (H/f"{t}.{k}.tsv").read_text().splitlines())
print("\n題材\t延べ\t空\t機械\t人(文書)\t人(本体)\t入口の初期化\t入口の重なり\t増えた\t使う所の前\t後\t消えた\t差し引き")
T=[0]*12
for t in("z12","z24","269"):
    i=sum(s*w for x,_,s,w,_ in E if x==t); o=sum(s*w for x,_,s,_,w in E if x==t)
    v=[n[t,x] for x in("空","機械","文書","本体")]; add=v[2]+v[3]+i+o; b,a=sites(t,"before"),sites(t,"after")
    r=[sum(v),*v,i,o,add,b,a,b-a,add-(b-a)]; T=[x+y for x,y in zip(T,r)]; print(t,*r,sep="\t")
print("計",*T,sep="\t")
