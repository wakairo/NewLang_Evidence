import re
def rewrite(t):
    """LiveTail, which v0 defers, as the struct that a program declares."""
    n=re.search(r'struct (\w+)\s*\{[^}]*Option\s*<\s*ptr\s*',t)
    if not n: return None
    name='LiveTail'
    return f'struct {name} {{ owned_ptr: ptr<{n[1]}>, owned_allocation: Allocation, owned_domain: LifetimeDomain }} '+t
