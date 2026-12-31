# 第31回 #2656 最終HEADの独立Track F

**指定F範囲で採用可。** HEAD `70a2ebe68041662039d129723578845e6eb7a626`、tree `1eddf197ccd5606e2e5b7d301abcba629b2b5a85`。実base `9f28497f0b37a52d7af1ddf74085bb57521ac3e1`、自然仮合成 `218b06da80230b9f51f5f8fd534b83c480508e6c` と同tree。直親 `5526400711aba422fbb3b2fbe3ca6f7d421cc391` からの唯一の変更は `tests/p2557/after_calls.py`。コンパイラとビルド入力の差分は0。実装側と別の従来のF CloudでGCC 14.2 Release frontend-only、Clang 19.1.7 ASan frontend-onlyをビルドした。 [最終RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243454593) · [前段の条件](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243379424) · [固定版](results/identity)

## 最終差分

swap後に既知falseが入る原本は通常CHECKと名前付きC17の双方0、`UNENTERED-ARM`。実呼出しを足し、長さ4のspanに対する添字9が評価されず0を返すことを、通常・確保失敗で確認した。swap後が未知Boolなら、腕は到達可能で元の長さの証明を使えず、両入口 `SPAN-ELEMENT-BOUNDS`。既存の内容・inode・更新時刻と未作成先を保全した。 `p2557_after_calls` はGCC ReleaseとClang ASanのコンパイラで各79/79。確定した自然仮合成のProduction f2も同テストを含め740/740。 [対照表](results/matrix.tsv) · [自然Production f2](https://github.com/wakairo/NewLang_Compiler/actions/runs/52896693218/job/163761458520)

## #2655と所有元

前回FでCHECK 0・C17 4だったM/Pの2原本を、最終HEADでは両入口0、厳格C17実行各8/8で確認した。Vacant・Denied・Sealedの公開原本と値をassertするC対照で、3確保の失敗全8通りを試した。選んだタグから0・1・5・6を返し、Copy payload付きDeniedも1。右項確保は到達時に1回だけで、成功時は一時領域を先に解放した。右項失敗時には解放を発行せず既存ownerの解放順が逆になる。二つの元がともに失敗した場合は一時領域のみ解放し、3回とも失敗なら解放0。閉じ忘れは両入口 `P6-AVAILABILITY-JOIN` と出力保全。 [入力と期待](inputs/plan.json) · [前回Fの未達観測](https://github.com/wakairo/NewLang_Compiler/issues/2557#issuecomment-8243238023)

読取り計装でSealedをタグ3のまま保ち、両腕の無責務タグ集合0x1/0x2を0x3へ広げた。実payload 14/29は各腕で同一。root/incarnation/Allocation region/Domainは腕1が7/10/1/1、腕2が20/23/2/2で、各腕の選択前後で一致した。旧2原本と有限タグ・Copy payloadの両例で、認証済みの2案と通常版の公開Cがバイト一致した。公開Pの試験専用計装でSealedタグ、解放呼出し、その他の行を維持して片側案の読み出し値1行だけを変えると、C17 4／`owner continuations need different C17 plans` となり既存・未作成先を保全した。 [観測表](results/paths.tsv) · [原ログ](results/raw-logs.tar.gz)

## 先行範囲

#2653・#2654の公開対照・目的拒否とCライブラリ／実験u8入口の判定を再確認した。34対照は25公開・9拒否で全期待と一致。厳格GCC、Clang、GCC ASan＋UBSanで各99/99。前回公開104本の診断・出力保全・通常実行は同一で、既存下限3055/3055も一致。GCCとClang ASanのholdingも通過した。ローカル全CTest・LLVM・非公開R入力はFの実測範囲外。 [証跡と復元](REPLAY.md)
