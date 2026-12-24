import runpy,subprocess,time,re,sys
sys.path.insert(0,'/x')
R=runpy.run_path('/home/user/NewLang_Compiler/tests/p2493/run.py')
SIG,CUT,UNDO,LINK,F=R['SIGNATURE'],R['CUT'],R['UNDO'],R['LINK'],R['FUNCTIONS']
def alive(d,leak=False):
    f=f"fn a0({SIG}) -> unit {{ whole(on, p, q, stable) }}\n"
    for k in range(1,d+1): f+=f"fn a{k}({SIG}) -> unit {{ if (on) {{ {LINK} }} else {{ unit }}; a{k-1}(on, p, q, stable); {'' if leak and k==d else UNDO} }}\n"
    return R['program'](2,F+f+f"fn top({SIG}) -> unit {{ a{d}(on, p, q, stable); {LINK if leak else 'unit'} }}\n",R['called']('top'),R['FOLLOW'],1)
def chain(d):
    f=f"fn a0({SIG}) -> unit {{ whole(on, p, q, stable) }}\n"
    for k in range(1,d+1): f+=f"fn a{k}({SIG}) -> unit {{ whole(on, p, q, stable); a{k-1}(on, p, q, stable) }}\n"
    return R['program'](2,F+f,R['called'](f'a{d}'),R['FOLLOW'],1)
for d in (0,1,2,3,4,5,6,8,12):
  o=[]
  for g in (alive,chain):
    open('/tmp/al.nl','w').write(g(d))
    for b in ('m9','b1'):
      a=time.time(); r=subprocess.run([f'/home/user/w/{b}/newlangc','--check','/tmp/al.nl'],capture_output=True,text=True); o.append((g.__name__,b,r.returncode,round((time.time()-a)*1000),re.findall(r'\[.*?\]',r.stderr)))
  print(d,o,flush=True)
