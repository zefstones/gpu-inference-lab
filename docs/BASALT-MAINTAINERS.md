# To the Basalt maintainers

Hello — I ran Basalt 0.5.7 with `qwen4exp` (Qwen4-35B-A3B, UD-Q4_K_XL) on a single RTX 4060 Ti 16 GB
with 32 GB RAM, and ended up with four small changes plus a set of measurements. Nothing here is a
request for support; two of the changes are bug fixes you may want, and the rest is data.

Base for all diffs: `f6b27767fd4d04d6336fcb8596477fc5be25007d`. Each applies cleanly there.

## Two fixes worth upstreaming

**1. Control tokens are not constrained by the grammar** (`src/program/grammar/guard.cpp`).
The grammar constrains visible tokens but not the control tokens that terminate a tool call, so a
completion can satisfy the grammar and still never close the call. Symptom in the wild: an agent loop
that gets a schema-valid prefix and no `tool_calls` in `finish_reason`. The patch adds the control
tokens of the active form to the constraint set.

**2. Nested object keys are emitted in declaration order** (`src/program/grammar/schema_convert.cpp`,
`schema_internal.hpp`).
For a nested object whose schema declares `second` before `first`, the grammar only accepts that order,
so a model that intends `first` first produces a call that the grammar then rejects — or is forced
into a key order it did not choose. The any-order rule is yours: it is PR #1426 (wrongdoug, `6b49017`), and `patches/002` here is our
adaptation of it, not an independent fix. In isolation the donor patch accepted a repeat of an
optional key that had already been given, so our version keeps state per declared key, rejects
duplicates, and leaves schemas with more than 4 declared fields on the old path. With that
adaptation, this live call passes with `finish_reason=tool_calls`:

```json
{"details": {"second": "a", "first": 1, "note": true}}
```

## Two optional ones

**3. Host-memory thresholds** (`src/program/serve/runtime.cpp`, `src/platform/memory.cpp`): stop at
3 072 MiB, warn at 4 096 MiB. On a 32 GB machine this is the difference between a slow request and a
dead desktop; it is a policy choice, not a defect, so it is offered as a diff and not a claim.

**4. Converter: Qwen4 MTP tensor widths** (`tools/convert/model_sections.py`). Without it the MTP
tensors for this model convert with the wrong widths. This was needed to build our pack at all.

## Measurements you might find useful

* **`k8v4` vs `int8` is workload-shaped.** `k8v4` (816 B/cell) decodes 7–24 % faster than `int8`
  (1 056 B/cell) from 32K up, but is 12–17 % slower on prefill; at 8K `int8` wins. 512K at `k8v4` on
  16 GB is only possible because of the smaller cell.
* **Teacher-forced fidelity against `basalt-quality-v2`.** Short slice: `fp16` 0.068 mean KLD /
  94.75 % top-1, `k8v4` 0.0729 / 95.06 %, `q4_0` 0.0815 / 94.75 %. At 13–21K context `fp16` itself
  rises to 0.1447 / 94.79 %, and all quantised formats land at 88.5–89.6 % top-1 — on different rows,
  all of them low-confidence rows. Long context costs more than quantisation does.
* **Speculative depth per class**: at 8K the same pack gives 99.6 tok/s on code at `spec 2` and
  85.0 at `spec 8`, while JSON goes 99.5 → 105.7. Acceptance (88.7 % code at `spec 2`, 92.7 % JSON)
  explains it; a global default `spec` will be wrong for one of the two.
* **512K conversation state**: 5 GB snapshot written in 2.43 s, restored in 1.47 s, the same task
  answered in 17.54 s against 233.89 s cold. It works well enough that it is the most useful thing on
  this machine.
* **1M** works once (1 048 045 tokens, 2 043 tok/s prefill) but needed a hint and failed on an earlier
  attempt; 768K–1M also produced tool-call delivery errors at `spec 0` that I could not isolate. If
  anyone has a theory, I would rather hand over the logs than guess.

Everything is MIT-compatible with your licence; the patches carry your copyright notice.
If you would rather take any of this as a PR, say so and I will send it in your format — otherwise
treat this as a field report from a 16 GB card.
