import re,sys
L=open(sys.argv[1]+'/LastTest.log',errors='replace').read()
F={l.strip().split(':',1)[1] for l in open(sys.argv[1]+'/LastTestsFailed.log')}
want=sys.argv[2:]
for b in re.split(r'\n(?=\d+/\d+ Testing: )',L):
    m=re.match(r'\d+/\d+ Testing: (\S+)',b)
    if not m or m[1] not in F:continue
    if want and m[1].split('.')[0] not in want:continue
    ls=[l for l in b.split('Output:',1)[1].split('<end of output>')[0].split('\n') if l.strip()]
    print('##',m[1])
    if want:print('\n'.join(x[:1200] for x in ls[-14:]))
    else:
        print('\n'.join(x[:200] for x in ls[-6:-1] if x.strip().startswith(('File','assert','raise')))[-420:]);print(ls[-1][:520])
