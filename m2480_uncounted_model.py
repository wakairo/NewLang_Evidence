"""#2480 数えない版の模型（Track M）。Pankの試験ではない。
名前を挙げた関数（insert_after, remove）だけがリンクを書く時、集合のどのノードを引数に渡しても、
「解放の時、x以外の生きたノードのどのリンクも x を指さない」が真かを調べる。
outsider=外の関数がリンクを1本書く / oneway=戻りリンクの無い片道のつなぎを混ぜる"""
import random
def run(seed,mode):
    R=random.Random(seed);N={0:[None,None],1:[None,None]};n=2   # 先頭2つ
    for _ in range(300):
        k=R.random();p=R.choice(list(N))
        if k<.5:                                    # insert_after(p)
            a=N[p][0];N[n]=[a,p];N[p][0]=n
            if a is not None:N[a][1]=n
            n+=1
        elif k<.6 and mode=='outsider': N[p][R.randrange(2)]=R.choice(list(N))
        elif k<.6 and mode=='oneway': N[n]=[N[p][0],None];N[p][0]=n;n+=1
        elif len(N)>1:                              # remove(p): 切り離して unchecked release
            a,b=N[p];N[p]=[None,None]
            if b is not None and b in N:N[b][0]=a
            if a is not None and a in N:N[a][1]=b
            if any(p in l for q,l in N.items() if q!=p):return 1
            del N[p]
    return 0
for m in('listed','outsider','oneway'):print(m,sum(run(s,m) for s in range(2000)),'/ 2000')
