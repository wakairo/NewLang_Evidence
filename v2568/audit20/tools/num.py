import json,sys
print(json.load(open('/home/user/a20/num.json'))[sys.argv[1]][sys.argv[2]])
