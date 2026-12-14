## R ACTUAL — 独立著者・クラウド実行境界

著者は独立 Track R agent（`/root/r_pank_freeze_reach`）。判断の初期入力はこの Issue、指定された [C RELEASE](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696079451)、および固定候補仕様本文のみ。候補 `d3f2fcea4290693b91be6891c29ecd4879a8c96a`、tree `727e42e8276e459bb00416fdfcd28af6fab56d1e`、親 `e6e6d8c90bb6f71f4f3e58203d2b85254f87b60c`。比較 compiler `3452a83fee2679057ff1c5366d1f7026cee774f2`、tree `b6bb3c7b254ef9e05adb9c1926fb4a25102b544a`。

Cloud は running / connected、Linux x86_64。新規専用領域 `/workspace/r-pank-2259.a4ip5X` で、初期入力と原本のみを先に保存した。lock UTC `2026-12-14T10:52:14Z`。この時点で compiler の source 取得・閲覧・build・実行、および他 track 成果・既存 fixture の閲覧は未実施。

上限は compiler build 1 回、固定 source 7 件（正 4／負 3）、native 最適化 `-O0` と `-O2`。case 番号順を用い、各 case は通常 CLI CHECK → C17 → strict GCC C17/native。負例は CHECK で終了する。正例の native は contracts=check の実値照合を条件とし、必要な検査が出力に残ることと、実行された経路を確かめる。最初の意味ある NONPASS を C と本 Issue に直ちに通知し、STOP 条件と未実行を保存する。