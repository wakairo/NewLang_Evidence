# #2652 の公開対照と旧原本の別回帰

PR HEAD `9406b6d07eab8873f231646c1707148bc6c278eb`、tree `a45188cd374591c1715a809cbcefd188af9dd550`。通常追跡・公開対照・旧原本の再実行は、これとコードが同じPコミット `b04f0b5aa622fcfc25c392cccef7d38630874eef` のDebug frontend（実行ファイルSHA-256 `78f275fa1b331eac9b189aa84dac59473de2e6d10524c361be323bab53cd1cda`）を使用。PRの追加差分は完成台帳の文書です。

公開104入力のうち、版内正74は両入口と厳格GCC14 nativeが成功、規範負17は両入口拒否。A12の優先順位3入力は現行本文で追加された構文として区分。Deferredの10入力は観測を残す。 [公開104行の観測](public.tsv) · [通常追跡](tracked-corpus.txt) · [規範裁定](https://github.com/wakairo/NewLang_Evidence/tree/c65caa4dee0d6f9a0b3f9856b2ce097d9f26042b/cycle31_m)

旧正22/22、旧負5/5拒否・目的規範4/5。目的の検査に到達していない1件は、AllocationとStorageのBackingRegionが異なる段階で拒否した。先頭の拒否は両入口で一致し、既存出力は保全。旧第29回の7系統は6/7、予定native20経路中18到達・18一致。HeapArrayのCopy条件と直接結果fieldの長さの対応が1件 `SPAN-ELEMENT-BOUNDS`。負例は7/7拒否し出力を保全。元原本のハッシュを実行前に確認した。 [旧入力集計](historical-aggregate.json) · [固定RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8241995926)
