# name|command
gawk-words|gawk/gawk '{for(i=1;i<=NF;i++)c[$i]++} END{n=0;for(k in c)n+=c[k];print n}' text.txt
gawk-lines|gawk/gawk '{a[NR]=$0} END{for(i=NR;i>0;i-=7)s+=length(a[i]);print s}' text.txt
gawk-gsub|gawk/gawk '{gsub(/e/,"EE");n+=length($0)} END{print n}' text.txt
xmllint|xml/_b/xmllint --noout big.xml
xmllint-format|xml/_b/xmllint --format --output /dev/null big.xml
diff-file|diff/src/diff text.txt text2.txt
diff-tree|diff/src/diff -r gawk/test /home/user/b18/43/bug/test
python-json|python3 -c "import json;d=[{'a':i,'b':str(i),'c':[i]*5} for i in range(200000)];s=json.dumps(d);print(len(json.loads(s)))"
perl-hash|perl -ne 'for(split){$c{$_}++} END{print scalar(keys %c),"\n"}' text.txt
cc1-O2|gcc-14 -O2 -c -o /dev/null -I/home/user/b18/43/fixed -I/home/user/b18/43/fixed/support -DHAVE_CONFIG_H -DGAWK -DDEFPATH="\"\"" -DDEFLIBPATH="\"\"" -DSHLIBEXT="\"so\"" -DLOCALEDIR="\"\"" /home/user/b18/43/fixed/array.c
