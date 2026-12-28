# PR 2604（腕と出口の64の上限を無くす）の審査（Track F、第20回）
- `arms.py newlangc 本数 種`：枝か出口が66〜129の関数を乱数で作る。生成Cの答えを、Pythonで計算した値と比べる。3本に1本は確かめを1つ抜き、断ることを見る。パスは直して使う。
- `failroom.py`、`failroom.patch`：`join_room` の確保を1回だけ失敗させ、受理しないことを見る。patch は `keep_common_length` だけを失敗させる版。
- `mixed-1876mb.nl`、`continue-53s.nl`：メモリと時間が大きい、正しいプログラム。
