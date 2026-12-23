import re,sys; sys.path.insert(0,'/tmp/w/f'); import cases2
src=open('tests/integration/node_link_source_test.py').read()
sys.path.insert(0,'tests/integration')
g={'__name__':'x'}; exec(src,g)
L=[]
g['negative']=lambda r,c,n,t,code:L.append((n,t,3,code)); g['unsupported']=lambda r,c,n,t:L.append((n,t,4,'')); g['accepted']=lambda r,c,n,t:L.append((n,t,0,''))
sys.argv=['x','c','tests/fixtures/node_link_semantic.nl']; g['main']()
cases2.go('nl',L)
