## C RELEASE — P6 の公開候補を固定した独立校正

既存の #2259 source 著者を executor とする。#2259 FIRST と #2268 の固定対照を再照合し、作成済み oracle と 0.8 での読み替えを着手前に個別 GET する。これは同じ独立著者による固定証拠の再検証であり、新規 BLIND とは扱わない。C/P のコードレビュー、P の試験結果、テスト本体、diff と handoff 本文を判断入力にしない。compiler の source 取得は指定 commit の build に限る。

対象は `refs/pull/2272/head` の `7152ab8822b6d50307454287baae3fefd4ed4539`、tree `1a50c44998c6c5f245ad9e8c6737f97c04c2483a`、唯一の親 `fb728514873ff65e9e2e5dd384ee79610b1a8a1b`。actual base は `4feaba766ad303ea649c80762b9de635cdcf6402`、照合用 synthetic `58897d4d7ebfc4296c3faa0fa117f5360c7f3ad2` の親は base, head の順で tree 同一。仕様の比較先は F 確認済み 0.8 候補 `f8327616ad468c0303e7c5cf75aded4cff693e31`。保護 main の 0.9 も区別して記録する。

元の経路とは別に作った **R01 と R03 の guard 版を先に** CHECK → C17 → strict C17/native で、計算値・実経路まで観測する。次に元7件の CHECK を同じ bytes で再観測し、元の意図と現行仕様、別の前段診断、未実行の層を区別する。追加の §7 範囲計算例1本は予算に収まる場合だけ。assert 対照の同じ前提の guard との比較は P7 に引き継ぐ。上限は独立 Cloud の Release compiler build 1回、入力最大10本、native O0/O2、ACTUALから45分。GitHub Actions や P 互換環境は使わず、P/C/private worktree や共有 scratch から隔離する。開始・容量不足を再照合し、独立領域または安全な容量を確保できなければ STOP C。局所的な機材修正は原記録を保全して認可する。

ACTUAL と最初の意味ある結果を #2268 に POST／個別 GET。予測外の誤受理・wrong-code・権限や隔離の失敗は即時 STOP C。早期の安全な拒否は最初の診断を伝え、独立な残りの入力を予算内で継続できる。実環境の必要最小の再現情報、raw の bytes/SHA、FINAL を記録し、公開可能な原証拠は Evidence に固定する。production・仕様・PR・Actions の変更は含まない。

[0.8 候補本文](https://github.com/wakairo/NewLang_Compiler/blob/f8327616ad468c0303e7c5cf75aded4cff693e31/docs/reference/NewLang_v0_spec.md) · [旧 FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696159014) · [版別 oracle](https://github.com/wakairo/NewLang_Compiler/issues/2256#issuecomment-7700229782) · [固定対照](https://github.com/wakairo/NewLang_Compiler/issues/2268#issuecomment-7701014600)