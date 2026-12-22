exec(open('shr.py').read()); R=re.findall(r"^\((\d+), 'c17stop'",open('big-vf.txt').read(),re.M)
o=[s for s in R if not re.search(r"loan_write\((\w+(?:@\w)?)\) \{ \|r\| \w+\(r, \1\)",gen(int(s))) ]
print(len(R),'without self read:',o)
