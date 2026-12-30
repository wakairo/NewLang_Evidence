import glob
ix=dict(l.rstrip('\n').split('\t') for l in open('in.idx'))
for f in sorted(glob.glob('reg?.tsv')):
    for l in open(f):
        a=l.rstrip('\n').split('\t'); n=ix.get(a[0].split('/')[-1][:-3],a[0])
        if a[1]!=a[3]: print('GAIN',n[-105:],a[2])
        if 'INTERNAL' in a[4]: print('INT',a[0][-20:],n[-105:],a[2])
