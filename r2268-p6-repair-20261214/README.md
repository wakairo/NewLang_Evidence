# P6 repair head independent calibration for Issue #2268

The original R author locked the new four sources and oracle before obtaining the repair head compiler build inputs. The unsigned-order source and separate oracle were locked after the first five measurements under the same build. The existing R03 guard bytes were restored from the author’s previous lock for the original budget option and never executed in this round; run records exist for just the six measured inputs.

Raw per-stage records preserve the exact commands, time, stdout, stderr, exit status, original emitted C17 and authored same-translation-unit witnessing C17. The three native-positive inputs have independent result observations under O0 and O2. Both static negative inputs have records of rejected clean named emits and absent C17 output files. The ordered-guard follow-up stopped during CHECK and has only a CHECK record. Compiler source and binaries are represented by provenance and hashes.

Run sha256sum -c SHA256SUMS from this directory, then compare the two input byte manifests from inputs using sha256sum -c ../raw/input.sha256 and sha256sum -c ../raw/order-input.sha256. The issue comment index pairs each public record with its verbatim archived comment body.
