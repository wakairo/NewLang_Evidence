# #2652 修正版の照合

対象HEAD `79541b5cbd96fc00486ea168d9438142c9bd06c9`、tree `f2c2673a3668f1a3439213428634b4323179c8fb`。固定Clang 23の厳格C17とASan、GCC14の厳格C17のそれぞれで `p2557_holding.integration` を手元再実行し成功。旧HEADでは未使用の解放用変数でClangが拒否していた。修正版では実際のdeallocateの出力にだけvolatileの解放呼出しを置く。 [旧失敗](https://github.com/wakairo/NewLang_Compiler/actions/runs/52887448777/job/163731008534) · [修正](https://github.com/wakairo/NewLang_Compiler/commit/79541b5cbd96fc00486ea168d9438142c9bd06c9)

手元のGCC14 Debug frontendのSHA-256は `9ed4e016fcffff165180bb8d2a0a6fb5df9c7ba5c340f1a4f4896069cce56935`。既存追跡は3,054件すべて一致。公開正74本・負17本、Deferredと現行版の追加構文を区分した。隔離した旧28の正22本は全件、負5本は両入口の拒否と出力保全、目的規範は4件。旧29の7系統は6系統、到達18/20、到達分18/18。残るHeapArray系統を公開の新作で再現し、別に原因調査している。 [公開実測](public.tsv) · [独立F](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8242367380) · [独立R](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8242310952)

採用に使う自然PR Fullは、同じHEADのままci-fullを付けて再開してから起動した2本。 [Compiler validation](https://github.com/wakairo/NewLang_Compiler/actions/runs/52889315092) · [Production](https://github.com/wakairo/NewLang_Compiler/actions/runs/52889314964)
