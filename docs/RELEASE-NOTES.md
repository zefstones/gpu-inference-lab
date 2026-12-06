# GPU Inference Lab — Qwen4 on Consumer Ada

First public snapshot, 2026-12-06. Research work, no support commitment.

## What this is

Configuration, patches, measurements and negative results from running Qwen4-35B-A3B
(`UD-Q4_K_XL`, ~38 GB pack, 3B active parameters) on a single RTX 4060 Ti 16 GB with 32 GB of RAM,
with the Basalt engine 0.5.7 adapted to Ada.

## Headline numbers, each with its own configuration

| Result | Configuration |
|---|---|
| 65.7 tok/s decode at 8K, 3 214 tok/s prefill | `int8` KV, no drafting, one request |
| 58.6 tok/s decode at 32K | `k8v4` KV, no drafting |
| 99.6 tok/s on code, 114.3 on JSON | 8K, `int8`, MTP `--spec 2` / `spec 3` |
| **512K restored from disk in 17.54 s** | `k8v4`, `spec 0`, vs 233.89 s cold, 523 705 tokens restored |
| 1 048 045 tokens in one request, 2 043 tok/s prefill | `q4_0` KV, `spec 0`, 525 s, experimental |

These come from different runs. They are not one simultaneous configuration, and the tables in
`BENCHMARKS.md` are the authority.

## What is in the release

* Five patches: two grammar fixes that made tool calls reliable, the optional host-memory thresholds
  for a 32 GB machine, the converter fix for Qwen4's MTP widths, and the Phase-Aware sampler kept as a
  research artifact.
* The seven-profile router configuration, sanitised to relative paths, with the reasoning for each
  KV format and drafting depth.
* `measure.py` — a stdlib-only TTFT/prefill/decode measurement against a running router.
* Documentation: install, benchmarks, limitations, research results, attribution, and the texts used
  to announce this work.

Not included, on purpose: model weights (Apache-2.0, downloaded from the publisher), the Looped-Qwen4
port (donor-based, no confirmed gain), the MICRO-EVAL harness and its withheld holdout cases.

## Findings worth the read

1. **Long context costs more fidelity than quantisation does.** The same `fp16` cache goes from
   0.068 to 0.145 mean KLD between short and 13–21 K context, while the KV format choice moves it by
   0.01–0.02.
2. **Drafting depth is workload-shaped.** JSON gains from `spec 8`, code is 15 % slower there than at
   `spec 2`. A single "best spec" does not exist.
3. **A wider value cache does not buy accuracy.** `int8` matches `k8v4` on top-1 at long context while
   costing 29 % more KV memory and 12–19 % decode.
4. **Two grammar bugs looked like model failures.** Control tokens not being constrained is our fix;
   the nested key order is an adaptation of upstream PR #1426 (we reject repeated keys, which the
   donor patch accepted).

## Negative results, published

Looped Qwen4 ported to SM89 but showed no confirmed quality gain and costs extra compute.
Phase-Aware Sampling scored the same as stock (2/4 each) and was 1.4 % slower. A 42.7 % draft
vocabulary measured harmful. `min_p=0.05` added no correct answers for 80 % more time. `int8` KV as a
"quality upgrade" over `k8v4` did not exist.

## Known issues

* 1M context passed once, with a verification hint; earlier attempts failed (wrong key, no tool call).
* 768K–1M produced tool-call delivery errors in other runs; not isolated.
* Experts cross PCIe instead of zero-copy: the host VMM mapping fails at load on this machine.
* One GPU, one OS, one driver, one model. Nothing here is verified on another Ada card.
* The package has not been built from scratch: the build ran in our working tree, and patch
  applicability was checked with `git apply --check` only.

## Licence

Our files: MIT. Basalt: MIT (© 2026 Jesús Gulfo). Qwen4: Apache-2.0. No weights are redistributed.
