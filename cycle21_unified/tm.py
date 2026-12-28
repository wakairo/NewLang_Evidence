import sys,os,subprocess,resource,time
# tm.py BIN OUT file...  : told and old, CPU s and MB
b,o=sys.argv[1:3]
for f in sys.argv[3:]:
    row=[]
    for old in (0,1):
        env=dict(os.environ,NL_STAT='1')
        if old: env['NL_OLD']='1'
        n=f"{o}/{os.path.basename(f)[:-3]}.{'old' if old else 'told'}.c"
        with open(n,'wb') as out, open(n+'.err','wb') as err:
            lib=b'export(c)' in open(f,'rb').read()
            L=n[:-2]
            p=subprocess.Popen([b,'--emit-c-library',L,f] if lib else [b,f],stdout=out,stderr=err,env=env)
            _,st,ru=os.wait4(p.pid,0)
        row.append(f"rc={st>>8} {ru.ru_utime+ru.ru_stime:.2f}s {ru.ru_maxrss//1024}MB {os.path.getsize(L+'.c' if lib and os.path.exists(L+'.c') else n)}B")
        last=[l for l in open(n+'.err') if l.startswith(('TOLD','LOST'))]
        if not old: s=last
    print(os.path.basename(f),' | '.join(row)); print('   ',''.join(s[-6:]).replace('\n',' ; '),flush=True)
