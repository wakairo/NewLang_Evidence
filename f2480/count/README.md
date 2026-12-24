# F #2480 — Pank版（試作の言葉）の条件の数え

対象は Track B の `b2480/vlist.py` の `CORE`（Evidence `c89eee13100adf50b5b29fcec7a6948d4524358a`）。**Pankの文ではなく、似せた言葉と小さな検査器での結果。** 検査器の中身は読まず、受理と拒否だけを見た。

- `count.py` / `count.txt`：Vの条件を1つずつ破ったCOREを検査器にかけた結果。`python3 count.py b2480`
- `dyn.py` / `dyn.txt`：受理される誤りを、Vの基本220例でASan／UBSan付きで走らせた結果（GCC 13.3）。`python3 dyn.py b2480 v2480`（`v2480` は Evidence `37b97c8dfb9b`）
