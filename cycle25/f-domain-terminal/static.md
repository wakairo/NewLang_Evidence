# 第25回 Track F Domain終端の静的照合（保留）

https://github.com/wakairo/NewLang_Compiler/issues/2136#issuecomment-8189718247

固定 b9575be3a15a33a664e8d3190246cafc4bed8dac / tree 2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e
比較元 5bca166c4cddc64d53c780bc1cdaad7722109ae0（merge base一致）。GitHub Git commit と compare により照合。変更8ファイルを固定refで取得。独立Cloud実行環境が未接続のため、以下の実行結果はすべて未確認。

## 読み取れた境界

- src/semantic_check.c L1515–1541。名前のある非Copy通常直和、2 variant以上、LifetimeDomain 1個と残りは空。単一引数でunit結果。空variantは複数でもこの判定を通る。従来のcustody型にはscalar loan結果の経路も残る。
- L1645–1674、1710付近。既知のlooseな実直和を要求。空腕ではDomainを記録せず、対象腕では実payloadとliveなDomainのvalueを照合。退出時はDomainがliveでなく権限がENDEDであることを要求。L22846付近では定義用に記号Domainを生成。
- L20013付近の腕の再生はcustody_caseもreplay_branch_state側。src/c17_copy_call_internal.h L2207–2219では単一腕の例外に実variant一致、第一仮引数の識別子、同型の単一引数、terminal情報とcasesビットを要求。生成CのReturn到達性は未測定。

## 再現と追加対照

固定版の p2557_holding.integration と tests/p2557/holding.py を参照。各入力に --check と --emit-c17-to out.c を適用。正例は同試験の確保記録付きでGCC/Clang C17実行。

- sealed_carry.pank は無確保。permit-returns.pank はdestroy後にReadyを終え、元allocationを解放する成功時 A1:1 F1、確保失敗はAbsentで N1:1 のみを期待。
- permit-live-root.pank は P3-GOVERNED-ROOTS-LIVE、permit-live-loan.pank は P3-REF-CONFLICT を両入口で期待。
- 独立対照として permit-returns.pank の Some 内、let life の直前に let spare = lifetime_domain(); を挿入。initialize の直後に finish_permit(Permit::Ready(spare)); を挿入し元のdestroy以降を維持。別Domainのrootが生きていてもspareだけ終了でき、上の成功・失敗記録を維持することを期待。対照はこの2つのfinish_permit呼出しのspareとlifeだけを交換。最初の終了で生きたrootを拒否することを期待。
- 定義のReady腕から finalize_domain(scope); だけを削除し、mainをAbsent呼出しだけに変更。未選択腕の終了漏れを定義で拒否するか確認。既存Holdingのother-domain、other-allocationと複数引数・非unitの非選択署名は基準版との比較が必要。

条文原本との全面照合、各対照の診断、C17・native実測、旧経路の回帰判定が残る。
