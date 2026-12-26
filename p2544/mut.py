import subprocess,sys,shutil
from pathlib import Path
R=Path("/home/user/NewLang_Compiler"); S=Path("/tmp/mut2544"); 
if not S.exists(): subprocess.run(["cp","-r",str(R),str(S)]); subprocess.run(["rm","-rf",str(S/".git")])
f="src/semantic_check.c"; o=(R/f).read_text()
M={
"no-fix":(" ||\n         nl_ordinary_copy_sum_type(a, edge->values[0].type)))\n        return true;","))\n        return true;"),
"return-effect-lost":("i < nl_control_exits_count(check->artifact->loop_returns); ++i) {\n        const NLControlExitView *edge =","i + 1 < nl_control_exits_count(check->artifact->loop_returns); ++i) {\n        const NLControlExitView *edge ="),
"no-end-check":("if (!end_bindings(check, check->function_binding_floor, syntax->span) ||\n        !end_operands(","if ((check->loop == NULL && !end_bindings(check, check->function_binding_floor, syntax->span)) ||\n        !end_operands("),
"lent-return":('if (!check->in_function_body || check->in_source_loan) {\n        fail(','if (!check->in_function_body || (check->in_source_loan && !check->loan_in_loop)) {\n        fail('),
"backedge-free":(": nl_loop_header_closure(loop.header, body.artifact->exits))",": (nl_loop_header_closure(loop.header, body.artifact->exits), NL_CHECK_OK))"),
"no-return-edge":("check->function_target, edge->state, edge->values, 1),\n                      syntax->span))\n                goto cleanup;\n        } else {","check->function_target, loop.entry, edge->values, 1),\n                      syntax->span))\n                goto cleanup;\n        } else {"),
"backedge-owner":("    if (continuing)\n        for (size_t i = 0; i < loop->bindings; ++i)","    if (false)\n        for (size_t i = 0; i < loop->bindings; ++i)"),
}
for n in sys.argv[1:] or M:
    a,b=M[n]; assert o.count(a)==1,(n,o.count(a)); (S/f).write_text(o.replace(a,b)); (S/"CMakeLists.txt").write_text((R/"CMakeLists.txt").read_text())
    q=subprocess.run(f"[ -d /tmp/mutb ] || cmake -G Ninja -S {S} -B /tmp/mutb -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 >/dev/null; ninja -C /tmp/mutb newlangc",shell=True,capture_output=True,text=True)
    if q.returncode: print(n,"BUILD",q.stdout[-600:]); continue
    ps=[(p,subprocess.Popen([sys.executable,"-B",str(R/"tests/p2544/run.py"),"/tmp/mutb/newlangc","gcc-14","none",p],stdout=-1,stderr=-1,text=True)) for p in("0","1","2","errors")]
    for p,x in ps:
        e=x.communicate()[1]; print(n,p,x.returncode,(e.strip().split("\n")[-1])[:150],flush=True)
