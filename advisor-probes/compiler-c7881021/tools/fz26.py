import sys
src=open('/home/user/probes/advisor-probes/compiler-569d7452/tools/fz.py').read()
i=src.index('S=[');j=src.index('\ndef mut')
S="S=[open(f).read() for f in glob.glob('/tmp/new/tests/p2557/holding/*')+['/home/user/n/own/%s.nl'%k for k in ('00_base','01_two_seq','03_in_helper','10_relay_open','11_some_first','13_beside_owner')]+glob.glob('/home/user/probes/advisor-probes/compiler-569d7452/owner-sums/1[1-6]*')+glob.glob('/home/user/probes/advisor-probes/compiler-569d7452/owner-sums/0[139]*')+['/home/user/probes/advisor-probes/compiler-569d7452/controls/%s.nl'%k for k in ('e2','e3','d_wrap','c_fill_returns_sum','e_relay3')]]"
exec(compile(src[:i]+S+src[j:],'fz','exec'))
