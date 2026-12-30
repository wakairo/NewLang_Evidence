from pathlib import Path
import json
import re
import sys

out, source=map(Path,sys.argv[1:])
tests=json.loads((source/'groups/oracle.json').read_text())
for side in ('base','head'):
    for name, plan in tests.items():
        folder=out/side
        text=(folder/(name+'.stdout')).read_text()
        assert (folder/(name+'.stderr')).read_bytes()==b''
        if plan['check'][side]:
            assert 'rollback=1 artifact=NULL' in text, (side,name,text)
        else:
            assert 'custody_valid=1' in text, (side,name,text)

head=out/'head'
for name in ('own-u1_unentered_arm_calls_function','own-u2_unentered_arm_direct_claim_function',
             'nested-known-owner-in-discarded-arm','inline-owner-closed-in-discarded-arm'):
    t=(head/(name+'.stdout')).read_text()
    assert re.findall(r'PUBLISHED-CALL .*? name=(\S+)',t)==['main'], (name,t)
    assert re.findall(r'known=1 retained=1 arm_variant=(\d+)',t)==['1'], (name,t)
    assert len(re.findall(r'PUBLISHED-ARM ',t))==1, (name,t)
subject=(head/'outer-owner-and-forgotten-write.stdout').read_text()
assert subject.count('name=close_letter body=1')==1
assert len(re.findall('known=1 retained=1 arm_variant=1',subject))==1
for name in ('own-u3_known_sealed_same_match','reached-owner-helper-with-mark','reached-heap-helper-with-mark'):
    assert 'name=close_letter body=1' in (head/(name+'.stdout')).read_text(), name
print('Published custody, absent hypothetical calls and arms, reached calls, and rollback verified.')
