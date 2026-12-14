## R raw — immutable CHECK records

```text
spec d3f2fcea4290693b91be6891c29ecd4879a8c96a
spec tree 727e42e8276e459bb00416fdfcd28af6fab56d1e
compiler 3452a83fee2679057ff1c5366d1f7026cee774f2
compiler tree b6bb3c7b254ef9e05adb9c1926fb4a25102b544a
compiler binary SHA256 a255792052196e4641add3db850e8099aee391a4b5bb4852ff4019cc6b8ea7ec
host Linux x86_64; GCC 14.2.0, Debian 14.2.0-19
compiler build exit 0, stdout 0 bytes, stderr 0 bytes
```

Full checkout first failed `fatal: cannot create directory at '.github': No space left on device` (exit 128). The scoped temporary setup then failed during sandbox mount-marker creation (exit 101, ENOSPC). A `/dev/shm` directory created by a separate command also vanished before extraction (exit 2). A single default Cloud shell streamed `git archive` at the exact fetched commit to its own command-local `/dev/shm`, checked the size and Git blob SHA for all 105 archived build inputs, reclaimed the R-owned fetch pack, then preserved the verified build inputs. The one build compiled 33 CMake production translation units directly with GCC `-std=c17 -Wall -Wextra -Wpedantic -Werror`, including the production CLI.

### 01_route

```text
UTC 2026-12-14T10:55:48Z
LC_ALL=C timeout 30s build/newlangc --check inputs/01_route.pank
exit 3
stdout: 0 bytes
stderr:
inputs/01_route.pank:11:42-11:44: error(unsupported)[USIZE-EQUALITY-SOURCE-PRECISION]: only one flat binary operation of names or typed literals is supported
```

### 02_wrong_guard

```text
UTC 2026-12-14T10:56:28Z
LC_ALL=C timeout 30s build/newlangc --check inputs/02_wrong_guard.pank
exit 3
stdout: 0 bytes
stderr:
inputs/02_wrong_guard.pank:11:5-11:50: error(precision)[USIZE-DIVISION-NONZERO]: this current divisor requires a nonzero guard on the continuing path
```

### 03_lane_share

```text
UTC 2026-12-14T10:56:37Z
LC_ALL=C timeout 30s build/newlangc --check inputs/03_lane_share.pank
exit 3
stdout: 0 bytes
stderr:
inputs/03_lane_share.pank:11:44-11:46: error(unsupported)[USIZE-EQUALITY-SOURCE-PRECISION]: only one flat binary operation of names or typed literals is supported
```

### 04_meter

```text
UTC 2026-12-14T10:56:39Z
LC_ALL=C timeout 30s build/newlangc --check inputs/04_meter.pank
exit 3
stdout: 0 bytes
stderr:
inputs/04_meter.pank:21:46-21:48: error(unsupported)[USIZE-EQUALITY-SOURCE-PRECISION]: only one flat binary operation of names or typed literals is supported
```

### 05_escaped_loan

```text
UTC 2026-12-14T10:56:42Z
LC_ALL=C timeout 30s build/newlangc --check inputs/05_escaped_loan.pank
exit 3
stdout: 0 bytes
stderr:
inputs/05_escaped_loan.pank:11:20-11:22: error(semantic)[USIZE-EQUALITY-TYPE]: == requires two exact core usize operands
```

### 06_pulse

```text
UTC 2026-12-14T10:56:55Z
LC_ALL=C timeout 30s build/newlangc --check inputs/06_pulse.pank
exit 3
stdout: 0 bytes
stderr:
inputs/06_pulse.pank:17:31-17:34: error(unsupported)[P5-EXPECTED-EXPRESSION]: expected name, call, registered aggregate or lexical block
```

### 07_readonly_update

```text
UTC 2026-12-14T10:56:58Z
LC_ALL=C timeout 30s build/newlangc --check inputs/07_readonly_update.pank
exit 3
stdout: 0 bytes
stderr:
inputs/07_readonly_update.pank:6:21-6:32: error(semantic)[P3-TYPE-MISMATCH]: argument semantic type does not match selected parameter
```

Fixed input hashes rechecked after retrieval recovery, and no edited source was run. No C17 emitter or native output was invoked because all seven CHECKs returned 3. [FIRST](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696159014) · [First NONPASS](https://github.com/wakairo/NewLang_Compiler/issues/2259#issuecomment-7696241443)