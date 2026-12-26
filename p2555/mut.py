import subprocess,sys
from pathlib import Path
R=Path("/home/user/NewLang_Compiler"); S=Path("/tmp/mut2555")
if not S.exists(): subprocess.run(["cp","-r",str(R),str(S)]); subprocess.run(["rm","-rf",str(S/".git")])
f="src/semantic_check.c"; o=(R/f).read_text()
M={
"sum-writes":("            (nl_ordinary_copy_sum_type(entry, place.type) ||\n             ordinary_copy_parent(","            (false ||\n             ordinary_copy_parent("),
"if-returns":("        joined_return_type(c, check->function_result) &&\n","        nl_ordinary_copy_member_type(c, check->function_result) &&\n"),
"if-values":("        (product || owning || link_pointer ||\n         joined_return_type(","        (product || owning || link_pointer ||\n         nl_ordinary_copy_member_type("),
"returning-field":("returning && joined_return_type(c, types[0]);","returning && nl_ordinary_copy_member_type(c, types[0]);"),
"one-edge-lost":("    if (ordinary && !join_copy_changes(check, post, 2, selected_array_edge,","    if (ordinary && !join_copy_changes(check, post, 1, selected_array_edge,"),
"exit-write-lost":("i < nl_control_exits_count(check->artifact->loop_returns); ++i) {\n        const NLControlExitView *edge =","i + 1 < nl_control_exits_count(check->artifact->loop_returns); ++i) {\n        const NLControlExitView *edge ="),
"return-leaves-owner":("    if (!end_bindings(check, check->function_binding_floor, syntax->span) ||\n        !end_operands(","    if ((check->loop == NULL && !end_bindings(check, check->function_binding_floor, syntax->span)) ||\n        !end_operands("),
"no-availability-join":("    if (continuing)\n        for (size_t i = 0; i < loop->bindings; ++i)","    if (false)\n        for (size_t i = 0; i < loop->bindings; ++i)"),
}
for n in sys.argv[1:] or M:
    a,b=M[n]
    if o.count(a)!=1: print(n,"COUNT",o.count(a)); continue
    (S/f).write_text(o.replace(a,b))
    q=subprocess.run(f"[ -d /tmp/mutb ] || cmake -G Ninja -S {S} -B /tmp/mutb -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 -DCMAKE_C_FLAGS=-Wno-error >/dev/null; ninja -C /tmp/mutb newlangc",shell=True,capture_output=True,text=True)
    if q.returncode: print(n,"BUILD",q.stdout[-400:]); continue
    ps=[(p,subprocess.Popen([sys.executable,"-B",str(R/"tests/p2555/run.py"),"/tmp/mutb/newlangc","gcc-14","none",p],stdout=-1,stderr=-1,text=True)) for p in("0","1","2","believed","owners")]
    print(n,[(p,x.communicate()[1].strip().split("\n")[-1][:130]) for p,x in ps],flush=True)
