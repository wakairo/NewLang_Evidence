import sys,json,pathlib,subprocess,tempfile,concurrent.futures as cf
K='/home/user/v34kit'; sys.dont_write_bytecode=True; sys.path[:0]=[K,K+'/src',K+'/text']
from run import verify; from versions import versions,sub
H=pathlib.Path('/home/user/honban/honban'); Yb=pathlib.Path('/home/user/yobi-result-keep/yobi')
def mut(l,n,m):
    g,f=versions(l)[n]; C=l=='c'
    eq='first->ready && second->ready && first->epoch == second->epoch'
    after=lambda x: sub(g,("audit, count);\n    free(session);","audit, count);\n    "+x))
    if m=='待機側の初期値7': return sub(f,("{0, 0, 0, false}","{0, 0, 7, false}")) if C else sub(f,("epoch: u64(0), ready: false","epoch: u64(7), ready: false"))
    if m=='くり返しが送信量を消す':
        if not C: return sub(f,("{ break !turned; } else { unit };","{ break !turned; } else { unit };\n        let zz = ref_from_ptr(write, session, ll); if (i == u64(1)) { store(zz@sent, u64(0)) } else { unit };"))
        if n<3: return sub(f,("i++) {\n        uint64_t op","i++) {\n        if (i == 1) session->sent = 0;\n        uint64_t op"))
        return sub(f,("i++)\n        turned = handle(first, second, session, audit, turned, i);","i++) {\n        if (i == 1) session->sent = 0;\n        turned = handle(first, second, session, audit, turned, i);\n    }"))
    if m=='2番の失敗を3と報告':
        if C: return sub(f,("free(first);\n        host_out(9, 2, 0);","free(first);\n        free(malloc(8));\n        host_out(9, 3, 0);"))
        return sub(f,("{ deallocate(r1, w1); host_out(u64(9), u64(2), u64(0)); return unit; }","{ match try_allocate_one<Session>() { None => { unit }, Some(h) => { let OneBacking { allocation: rx, raw: wx } = h; deallocate(rx, wx) }, }; deallocate(r1, w1); host_out(u64(9), u64(3), u64(0)); return unit; }"))
    if m=='くり返しの中で返し忘れ': return sub(f,("bool turned = false;\n","bool turned = false;\n    void *lost = malloc(8);\n    (void)lost;\n"))
    if m=='受けた操作が記録を変える': return sub(f,("        audit->last = code;\n    }","        audit->last = code;\n    } else\n        audit->last = 0;"))
    if m=='失敗の番号を誤る': return sub(f,("host_out(9, 2, 0)","host_out(9, 3, 0)"))
    if m=='後：返し忘れ': return after(f"if (!({eq}))\n        free(session);")
    if m=='後：無効な番地': return after(f"free(session);\n    if ({eq})\n        ((struct session *)0)->sent = 1;")
    if m=='後：あふれ': return after(f"free(session);\n    if ({eq})\n        count += UINT64_MAX;")
    if m=='後：止まらない': return after(f"free(session);\n    if ({eq})\n        for (;;)\n            ;")
    if m=='同じ番号の後のMOVEが止まらない':
        return sub(g,("    if (!read(standby@ready)) { return u64(7); } else { unit };\n    let used = read(active@used);\n    let there","    if (!read(standby@ready)) { return u64(7); } else { unit };\n    if (read(standby@epoch) == read(active@epoch)) { loop (k = u64(0)) { if (k == u64(1)) { break unit; } else { unit }; continue(k); } } else { unit };\n    let used = read(active@used);\n    let there"))
J=[]
def add(m,jobs,ns): J.extend((j,n,m) for n in ns for j in jobs)
c=['1-c','2-c','3-c']; p=['1-pank','2-pank','3-pank']; yc,yp=['yobi-c'],['yobi-pank']
add('くり返しが送信量を消す',yp+p,[1]); add('くり返しが送信量を消す',yp+['1-pank','3-pank'],[2]); add('くり返しが送信量を消す',p,[3])
add('くり返しが送信量を消す',yc+c,[1,2])
add('くり返しの中で返し忘れ',yc+c,[1]); add('受けた操作が記録を変える',['1-c'],[2]); add('失敗の番号を誤る',['1-c'],[1])
for m in('後：返し忘れ','後：無効な番地','後：あふれ','後：止まらない'): add(m,['2-c'],[5])
add('後：返し忘れ',['1-c','3-c'],[5]); add('同じ番号の後のMOVEが止まらない',p,[5])
for m in('2番の失敗を3と報告','待機側の初期値7'):
    add(m,yc+c+['yobi-pank','1-pank'],[1]); add(m,yc+c+['yobi-pank','1-pank','3-pank'],[2]); add(m,c+p,[3])
def go(x):
    j,n,m=x; l=j.split('-')[1]; d=(Yb/f'1-{l}' if j[0]=='y' else H/j)
    r=verify('v34box',l,mut(l,n,m),n,d/'evidence'/str(n)); return m,j,n,''.join(v[0] for v in r['said'].values()),r['seconds'],r['text'][-200:] if 'u' in ''.join(v[0] for v in r['said'].values()) else ''
if sys.argv[1:]==['try']:
    seen=set()
    for j,n,m in J:
        l=j.split('-')[1]; s=mut(l,n,m)
        if (l,n,m) in seen: continue
        seen.add((l,n,m)); t=pathlib.Path(tempfile.mkdtemp()); (t/'host.h').write_text(open(K+'/host.h').read())
        if l=='c': (t/'route.c').write_text(s); r=subprocess.run(['gcc-14','-c','route.c'],cwd=t,capture_output=True,text=True)
        else: (t/'route.nl').write_text(s); r=subprocess.run(['/home/user/recheck/a/b/newlangc','--check','route.nl'],cwd=t,capture_output=True,text=True)
        if r.returncode: print(l,n,m,r.stderr[:400])
    print(len(J),len(seen))
else:
    with cf.ThreadPoolExecutor(3) as e:
        for f in cf.as_completed([e.submit(go,x) for x in J]): print(*f.result(),sep='\t',flush=True)
    print('終わり')
