# 第23回 Track P 配列の入替えの要約

公開基点 `ec0fd296e54facaf55a935917cab30123d6b3306`、tree `74ed0e308031ed0bd89fd5878dd88596ce5eb7bf`。P の固定候補 `236bb5dc2a1f4a77e8cc1291df684eee81f9f649`、tree `96c4d2d52af50145d55473515f0b9fe1a3fac17a`。GCC14.2 Release frontend の `newlangc` は `8feda6e772132a096b5f5fda02eecb032c7d3d77bacf2ba3a495a6a9fe723471`。通常の保持値上限は4,096。 [オーナーの選択](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8175765849) · [適用方針](https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8175941829)

§§3.2c、13.5c、18.7 に従い、交換を宣言済みの固定フィールドをたどった実配列 place へ当てはめる。write ref の貸出しと既存の `heap_array_idle` を確認し、新しい長さの同一性と未知の要素を持つ抽象的な配列で現在値を更新する。記録は配列全体への `Exchange` として呼び出し元の要約に伝える。実際の確保・解放・移転は実体の検査と生成 C が担う。正確なフィールドを選べない時や重なりを示せない時は、既存の実体検査へつなぐ。

原本の Git blob とローカル SHA-256 を確認した。V07 と G07 は固定候補の通常 CHECK と記名 C17 に到達し、GCC14.2 と Clang23.1.3 の O0/O2、通常とASan+UBSanの16 native で成功。すべての走行で V07 は18確保・18解放、G07 は14確保・14解放。同じ順序の解放を照合した。B19 は CHECK で従来の `FIELD-STALE-BASE`。基線の V07 は `P3-RESOURCE-LIMIT`。

固定試作が指定した7負2正の source は公開 Git blob と同一。通常、本体先、要約先の3入口で7件を従来の先頭診断コードで拒否し、記名出力の元bytesを保持。2正例は O0/O2、正常・初回確保失敗・後続確保失敗で42 native 観測。追跡CLIの従来3,000行に exit/診断の差はなく、追加はこの9行。 [指定対照の原本](https://github.com/wakairo/NewLang_Evidence/tree/3a99e1fe41d58b371122ec4c271989f6afbeab6f/advisor-probes/compiler-ec0fd296/adversarial)

要約先で追加72 native 観測。確保失敗では元の長さ8、要素73と旧配列の解放を保ち、成功時は長さ1と新しいゼロ要素を得た。値の直和の移送後に取り出した所有者と、Cへ渡す実際の新しいspanも正常・初回・後続失敗を照合。借りた所有者入り直和とCへの所有者carrierは、基線と同じ診断で拒否した。C連携の実行は生成された `lib.c` と `lib_extern.c` の両方をコンパイルする。

小型の転送Exchangeの compiler では、既存の記名出力テスト支援で全1,124箇所の allocator failure と flush/close/commit を注入した。前のファイルを保持し、一時出力を除去して再試行を完了した。

固定候補の GCC14.2 Debug＋curated LLVM23.1.3 は 06:13:20–07:03:01 UTC に通常の全1,473登録を実行し、すべて通過した。終了コード0、2,981.06秒。実行一覧と登録一覧を行単位で照合した。`p2596_ways` は45.63秒、`p2596_exchange` は3.08秒、`p2476_specialized_programs` は35.64秒。Releaseの関連13登録もすべて通過。Debugの通常 `newlangc` のSHA-256は `a397eced27baa3453d7b438542570276fb25c960733ac129707577e910091813`。この記録はP固定候補での観測。
