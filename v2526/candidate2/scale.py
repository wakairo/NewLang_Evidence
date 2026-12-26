import subprocess,resource,os,re
# 使い方（このフォルダで）: scale.py main 統合版
import sys
C={'main':sys.argv[1],'c2':sys.argv[2]}
base=open('bad_9502.nl').read()
def tm(c,s):
    p='/tmp/sc.nl'; open(p,'w').write(s); b=9e9
    for _ in range(3):
        q=subprocess.Popen([c,'--check',p],stdout=subprocess.PIPE,stderr=subprocess.STDOUT); o=q.stdout.read().decode(); _,st,u=os.wait4(q.pid,0); b=min(b,u.ru_utime+u.ru_stime)
    e=re.search(r'nl:(\d+:\d+).*\[(.*?)\]',o); return f"{b*1e3:7.0f}ms {e.groups() if e else 'ok'}"
def show(n,s): print(f"{n:22}",*(k+' '+tm(c,s) for k,c in C.items()),flush=True)
for k in (6,8,12):
    p=''.join(f', e{j}: usize' for j in range(k)); gd=''.join(f'    if (e{j} > n) {{ return false; }} else {{ unit }};\n' for j in range(k))
    show(f'引数と確認+{k}',base.replace('off: usize)','off: usize'+p+')').replace('    let d = array_span',gd+'    let d = array_span',1).replace('usize(10), usize(3)','usize(10), usize(3)'+', usize(1)'*k))
for k in (2,4):  # 同じ誤った関数でなく、正しい関数の数
    ok=open('less/CVE-2017-9502.nl').read(); d,m=ok.split('fn main()',1)
    ds=''.join(d.replace('fn strip',f'fn strip{j}') for j in range(k)); calls=''.join(f'    let r{j} = loan_write(d) {{ |w| loan_read(s) {{ |q| strip{j}(w, q, usize(10), usize(3)) }} }};\n    assert(r{j});\n' for j in range(k))
    m2=m.replace('    let r = loan_write(d) { |w| loan_read(s) { |q| strip(w, q, usize(10), usize(3)) } };\n    assert(r);\n',calls)
    show(f'正しい関数×{k}',ds+'fn main()'+m2)
show('正しい関数×1',open('less/CVE-2017-9502.nl').read())
show('元の正例（確認つき）',open('ok_9502.nl').read())
