### PREDICTIONS.md — 実測前の予測

| 原本 | 既定 check | 明示 assume |
| --- | --- | --- |
| `01-div-order-copy.nl` | 通常 CHECK と C17 発行を受理。生成 C の1件の assertion について条件評価と失敗経路を予測。strict C17 O0/O2 と native は正常、商7・最終値0を `observe` で確認する。 | 受理。C17 から契約の runtime 条件評価・trap 経路を省くと予測。通常の2回の置換、除算、観測分岐は同じ意味を保ち、両 native 実行で同じ値。 |
| `02-add-sub-bounds.nl` | 通常 CHECK と C17 発行を受理。生成 C の2件の assertion について条件評価と失敗経路を予測。strict C17 O0/O2 と native は正常、結果 `0,236` を `observe` で確認する。 | 受理。C17 から契約の runtime 条件評価・trap 経路を省くと予測。加減算と観測分岐は同じ意味を保ち、両 native 実行で同じ値。 |
| `03-div-other-value.nl` | 非ゼロ前提を証明できず静的拒否。C17 発行要求の成果物 stdout は0 bytes。strict C17・native は未到達。 | 同じ静的拒否。 `sampled` の真の fact で `cell` の除算を受理しない。発行・実行の後続は同じ。 |
| `04-false-check-trap.nl` | 通常 CHECK と C17 発行を受理すると予測する。C17 に条件から到達する診断付き trap、又は等価な無条件 trap。strict C17 ビルド後、時間上限付き native 観測で診断付き異常終了を確認する。 | 実測対象外。偽の契約を assume で実行しない。 |

01・02 の各正常 native は終了値0、stdout・stderr 各0 bytes を予測する。C17 の assertion 由来の評価・失敗経路と、観測用の普通の分岐・ループは区別する。実装が等価に check を最適化する場合や assume に検査を残す場合は実測上の形の差を記録し、規範違反の判定と区別する。04 の終了状態は診断と合わせて記録し、特定の exit code や文言を規範条件に含めない。通常 CHECK や発行の先行層で止まった場合は、対象判定と未実行の後続を区別する。

モードの対照は、契約モードの指定を省略した通常 CLI と、通常 CLI で `contracts=assume` を明示した実行。CLI のオプション綴りは固定 HEAD の RELEASE で公開インターフェースを照合する。候補の取得・ビルド・実測はその別 RELEASE 後。
