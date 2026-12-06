# GPU Inference Lab — Qwen4 on Consumer Ada

**35B MoE · 16 GB VRAM · 32 GB RAM · up to 1M context**

Repository: https://github.com/zefstones/gpu-inference-lab

Qwen4-35B-A3B (`qwen4exp`, 40 layers, 256 experts top-8) running locally on a single consumer
NVIDIA Ada card with the [Basalt](https://github.com/jesdga95/basalt) engine, adapted and tuned
on an RTX 4060 Ti 16 GB. This repository is a research record: patches, configuration, measurements
and negative results. It is not a product and comes with no support commitment.

## What is measured here

Every number below was measured on the hardware in `INSTALL.md`, on the v3 pack
(`Qwen4-35B-A3B UD-Q4_K_XL`, baseline 4-bit), and none of them are projections.
The exact command, sampling and caveats for each row are in `BENCHMARKS.md`; rows come from
different runs and **must not be read as one simultaneous configuration**.

| Context | KV | Prompt tokens | Prefill tok/s | Decode tok/s | Drafting |
|---:|---|---:|---:|---:|---|
| 8 192 | `int8` | 7 800 | 3 214 | 65.7 | off (`--spec 0`) |
| 32 768 | `k8v4` | 32 680 | 2 791 | 58.6 | off |
| 65 536 | `int8` | 65 448 | 3 374 | 45.2 | off |
| 262 144 | `k8v4` | 262 056 | 2 683 | 46.9 | off |
| 8 192 | `int8` | short | — | 99.6 (code) / 114.3 (JSON) | MTP, `spec 2` / `spec 3` |
| 32 768 | `k8v4` | ~9.9 K | 2 289 | — | MTP, `spec 8`, TTFT 4.2 s |

Two results are worth calling out because they are unusual for this card:

* **512K context restored from disk in 17.54 s** against 233.89 s for the same cold task
  (523 705 tokens restored, TTFT 12.20 s, decode 40.8 tok/s). Single end-to-end PASS.
* **1 048 045 tokens** processed and a correct tool call produced (prefill 2 043 tok/s, decode
  30.8 tok/s, 525 s). Experimental, one document, with a hint; see `LIMITATIONS.md`.

## What is in the box

| Path | What it is |
|---|---|
| `patches/` | Engine patches: our control-token grammar fix, an adaptation of upstream PR #1426 for nested keys, the optional RAM-guard thresholds, the converter fix for Qwen4 MTP widths, and the Phase-Aware sampler kept as a research artifact |
| `configs/` | Seven-profile router example, the profile table, RAM-guard settings |
| `tools/` | `measure.py` (one-request TTFT/prefill/decode), `apply-patches.sh` |
| `BENCHMARKS.md` | Every measurement with hardware, engine, pack, KV, drafting and sampling |
| `RESEARCH-RESULTS.md` | MICRO-EVAL, BF16 fidelity audit, KV precision study, Looped and Phase-Aware results — including the ones that failed |
| `LIMITATIONS.md` | What is not proven, the 1M caveats, the memory cliffs |
| `ATTRIBUTION.md` | Where every capability came from, and the licence of every component |
| `docs/` | Ready-to-post texts: release notes, Reddit, a note to Basalt's maintainers, an invitation to test on other Ada cards |

## Quick start

1. `INSTALL.md` — toolchain, build, patch, pack, first run.
2. `configs/profiles.md` — which of the seven profiles to use for what.
3. `tools/measure.py` — reproduce a short decode measurement against your own router.

## Provenance in one paragraph

The engine is Basalt (MIT), which forks Strata (MIT) and borrows kernels from Infernix, ggml and
llama.cpp. QSA sparse attention, GDN, the MTP drafter, the KV formats, resident experts and PLE
direct I/O are upstream engine features; the model architecture is Qwen's. What is ours: the Ada
build and placement profile, the memory-threshold split in the RAM guard, the seven-profile router,
the grammar fixes, the conversation snapshot path we verified at 512K, and the measurement work
(including the negative results). `ATTRIBUTION.md` states each one line by line.

## Licence

Our own files (patches, configuration, documentation, tools) are released under **MIT**.
Upstream components keep their own licences — see `ATTRIBUTION.md`. Model weights are **not**
included; Qwen4-35B-A3B is Apache-2.0 and is downloaded from its publisher.

## Status

**Not yet built from this package.** The build described in `INSTALL.md` comes from our working
tree; it has not been reproduced by applying this package to a fresh checkout (see the last section of
`INSTALL.md`). Patch applicability is checked, the build is not.

Research work, frozen. Negative results are published alongside the positive ones on purpose:
predicting what a 16 GB card cannot do is as useful as what it can.

## Ready-to-run package

* `engine/` - the portable Windows engine archive: launcher, resource guard, the seven-profile router configuration,
  OpenCode config, dependencies, licences. Quick start in `engine/README.md`; what was actually run on it in
  `engine/RELEASE-NOTES.md`.
* `model/` - the Hugging Face model card and SHA256 for the ready-to-run pack
  `zefstones/Qwen4-35B-A3B-UD-Q4_K_XL-Ada-v3` (38 071 502 743 bytes). The weights are not in this repository.
