import re
def cases(r):
    for k in range(120):
        p=''.join(r.choice('ab*?*') for _ in range(r.randrange(7))); n=''.join(r.choice('ab') for _ in range(r.randrange(8)))
        w=re.fullmatch(p.replace('*','.*').replace('?','.'),n) is not None
        yield 'glob',[('in','u8',list(p.encode())),('in','u8',list(n.encode()))],w,[]
