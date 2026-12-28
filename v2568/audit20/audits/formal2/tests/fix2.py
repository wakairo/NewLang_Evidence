def ed(x,reps):
    p='fixed/%s/shelf.c'%x; s=open(p).read()
    for a,b in reps:
        assert s.count(a)==1,(x,a,s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
ed('A',[
("""/*@ requires \\valid_read(p + (0 .. SIZE - 1));
    assigns \\nothing; */""","""/*@ requires \\valid_read(p + (0 .. SIZE - 1));
    assigns \\nothing;
    ensures \\result <= 65535; */"""),
("(i == 1 ==> v <= 255);","(i == 1 ==> v <= 255) && v <= 65535;"),
("        if (extra + size > n","        //@ assert extra <= 1;\n        if (extra + size > n"),
])
