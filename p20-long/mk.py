import sys; sys.argv=['x','none']; s=open('/tmp/p20/gt/grow.py').read().rsplit('\nmain()',1)[0]; exec(s)
import pathlib
for x in('straight','apart'):
    for n in(100,150,200,300,400,600): pathlib.Path(f'/tmp/p20/gl/{x}-{n}-ok.nl').write_text(text(x,n,0))
