cd /home/user/NewLang_Compiler; git ls-tree -r --name-only origin/main | grep '\.nl$' > /tmp/w/nl.txt; wc -l < /tmp/w/nl.txt
cd /tmp/r3; one(){ a=$(/tmp/b4/newlangc --check $1 2>&1 </dev/null; echo $?); b=$(/tmp/bb4/newlangc --check $1 2>&1 </dev/null; echo $?); [ "$a" = "$b" ] || echo "DIFF $1"; }; export -f one
timeout 170 xargs -a /tmp/w/nl.txt -P4 -I{} bash -c 'one {}'; echo rc=$?
