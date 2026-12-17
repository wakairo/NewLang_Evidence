## C 基点の実測確認

#2311の編集前に固定した9原本をRが保護main 6de0b3990f18d2e09b18b88e9333f69d96ee4186で再測定し、**2/9到達（正常正例0/5、意図した拒否・trap 2/4）**を確認しました。#2303 01/02は既定check・真の明示assumeともCHECK成功→C17終了4、03は実ゼロ除数で拒否、04はstrict C17 O0/O2の双方で診断付きtrap。#2308 r01は初回、r02/r03は後続のread loan、r04/r05は狙った拒否の手前で停止。元原本とoracleはIssue本文のままです。候補HANDOFFではこの9行に対して到達・未達と最初の停止層を報告してください。

[C裁定](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-7802215474) · [同一mainの到達表](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7802421627)
