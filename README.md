# GPU Inference Lab — Qwen4 on Consumer Ada

<p align="center">
  <a href="https://huggingface.co/looch/Qwen4-35B-A3B-UD-Q4_K_XL-Ada-v3"><img src="https://img.shields.io/badge/%F0%9F%A4%97_Download_Model-38.07_GB-FFD21E?style=for-the-badge" alt="🤗 Download Model — 38.07 GB"></a>
  <a href="https://github.com/zefstones/gpu-inference-lab/releases/tag/engine-v1"><img src="https://img.shields.io/badge/%E2%9A%A1_Download_Portable_Engine-62.59_MB-2ea44f?style=for-the-badge" alt="⚡ Download Portable Engine — 62.59 MB"></a>
</p>

**35B MoE · 16 GB VRAM · 32 GB RAM · up to 1M context**

🤗 **[Model pack on Hugging Face](https://huggingface.co/looch/Qwen4-35B-A3B-UD-Q4_K_XL-Ada-v3)** · ⚡ **[Portable engine release](https://github.com/zefstones/gpu-inference-lab/releases/tag/engine-v1)** · Repository: https://github.com/zefstones/gpu-inference-lab

Qwen4-35B-A3B (`qwen4exp`, 40 layers, 256 experts top-8) running locally on a single consumer
NVIDIA Ada card with the [Basalt](https://github.com/jesdga95/basalt) engine through its
[Basalt-Ada](https://github.com/KurrynDev13/Basalt-Ada) Ada Lovelace port, tuned on an RTX 4060 Ti
16 GB. This repository is a research record: patches, configuration, measurements
and negative results. It is not a product and comes with no support commitment.

## Quick start

Two downloads and one command. Nothing is compiled and nothing is converted on your side; this path was run on the
reference machine with the archive unpacked in a separate folder (details in `engine/RELEASE-NOTES.md`).

1. **Model pack - 38.07 GB** (one file): 🤗 [looch/Qwen4-35B-A3B-UD-Q4_K_XL-Ada-v3](https://huggingface.co/looch/Qwen4-35B-A3B-UD-Q4_K_XL-Ada-v3)
   `Qwen4-35B-A3B-UD-Q4_K_XL-v3.basalt`, 38 071 502 743 bytes, SHA256 `9853a63c06722dd7d2e62d87670207d07086fcbb4b5f54b91280cd7caffa0733`.
   This is a ready-to-run pack for the Basalt engine, not a universal GGUF and not a model we trained.
2. **Portable engine - 62.59 MB**: ⚡ [engine-v1 release](https://github.com/zefstones/gpu-inference-lab/releases/tag/engine-v1)
   `gpu-inference-lab-engine-win-x64-cuda13-v1.zip`, 62 588 348 bytes, SHA256 `b56e925a9c72d1b1a5e9c7382b138369c0d325e0d4c8fdb7fc51efcdac97563b`, 187 files with `checksums/SHA256SUMS`.
   Unpack it into a folder of your choice and keep the layout: `bin\basalt.exe` finds `serve\` next to itself.
3. **Once**: `.\setup.ps1` - creates `runtime\venv` and installs `requirements.txt` there (needs network; nothing system-wide).
4. **Put the pack in `models\`**, then start the engine:

   ```powershell
   .\start.ps1                       # pack from models\, server on http://127.0.0.1:18246/v1
   .\start.ps1 -Model D:\Qwen4\Qwen4-35B-A3B-UD-Q4_K_XL-v3.basalt -Port 18247
   ```

5. **Connect a client**: `http://127.0.0.1:18246/v1` is OpenAI-compatible; `engine/opencode.json` is a ready
   OpenCode provider entry. The engine loads one profile at a time, on first request, and unloads it when idle.

**Requirements** (the measured machine, nothing else is verified): RTX 4060 Ti 16 GB, Ryzen 7 7800X3D, 32 GB DDR5,
NVMe SSD, Windows 11, driver 616.64, CUDA 13 runtime libraries (`cublas64_13.dll`), Microsoft VC++ 2015-2022 x64,
Python 3.12+, a system-managed pagefile, about 45 GB of free disk for the pack plus up to 16 GB for parked 512K
conversations. Details: `engine/DEPENDENCIES.md`; failure modes: `engine/README.md#troubleshooting`.

**The seven profiles** - one physical pack, seven launch configurations, all on `127.0.0.1`:

| Profile | Context | KV | MTP | Vision | Use it for |
|---|---:|---|---:|---|---|
| `Qwen4-FAST` | 16 384 | `int8` | 2 | dynamic | short tasks, maximum speed (99.6 tok/s decode, code) |
| `Qwen4-BALANCED` | 32 768 | `k8v4` | 3 | dynamic | everyday work, images (114.3 tok/s, JSON) |
| `Qwen4-LONG` | 262 144 | `k8v4` | 4 | off | long documents (42.1 tok/s on a 262 K prompt) |
| `Qwen4-ULTRA-512K` | 524 288 | `k8v4` | 0 | off | full 512K window, disk state (repeat 17.54 s vs 233.89 s cold) |
| `Qwen4-HYBRID-32K` | 32 768 | `k8v4` | 2 | off | hybrid expert placement (74.3 tok/s decode) |
| `Qwen4-ULTRA-768K` | 786 432 | `q4_0` | 0 | off | experimental, manual selection |
| `Qwen4-ULTRA-1M` | 1 048 576 | `q4_0` | 0 | off | experimental, maximum window |

`start.ps1` runs the server under `guard.py`: free RAM below 3072 MiB, commit charge at 85% or any GPU at 80 C stops
it, and logs land in `logs\<timestamp>\`. Limits of the published numbers and of the long profiles:
`engine/LIMITATIONS.md`.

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

## Reading order

1. `INSTALL.md` — toolchain, build, patch, pack, first run.
2. `configs/profiles.md` — which of the seven profiles to use for what.
3. `tools/measure.py` — reproduce a short decode measurement against your own router.

## Provenance in one paragraph

The engine is Basalt (MIT) through the Basalt-Ada Ada Lovelace port (MIT, KurrynDev13) at base commit
f6b27767, which forks Strata (MIT) and borrows kernels from Infernix, ggml and llama.cpp. QSA sparse attention, GDN, the MTP drafter, the KV formats, resident experts and PLE
direct I/O are upstream engine features; the model architecture is Qwen's. What is ours: the placement profile and the 16 GB tuning, the memory-threshold split in the RAM
guard, the seven-profile router, the grammar fixes, the conversation snapshot path we verified at
512K, and the measurement work (including the negative results). `ATTRIBUTION.md` states each one
line by line.

## Licence

Our own files (patches, configuration, documentation, tools) are released under **MIT** — see
`LICENSE`, which is unchanged. Upstream components keep their own licences — see `ATTRIBUTION.md`
for the component-by-component map, and `NOTICE` for the notices that must travel with copies.
Model weights are **not** included; Qwen4-35B-A3B is Apache-2.0 and is downloaded from its
publisher.

MIT permits commercial use, modification and redistribution. It does not transfer copyright, and it
does not grant rights to the project name or to any third-party component.

## Commercial licensing

No broader licence is required for the code in this repository: it is MIT, and commercial use is
already permitted.

Licensing of separately distributed components, if any, is arranged individually and in writing.
Enquiries: zefstones@gmail.com.

No paid services are offered: no audits, no retainers, no consulting, no maintenance plans. No
support, SLA, response-time commitment or obligation of any kind is offered or implied by this
repository, by the sponsorship and donation links, or by any reply to an enquiry.

## Status

**Not yet built from this package.** The build described in `INSTALL.md` comes from our working
tree; it has not been reproduced by applying this package to a fresh checkout (see the last section of
`INSTALL.md`). Patch applicability is checked, the build is not.

This is why nothing here is offered as a supported build: a written agreement is required before
any commitment exists, and none is offered by default.

Research work, frozen. Negative results are published alongside the positive ones on purpose:
predicting what a 16 GB card cannot do is as useful as what it can.

## Ready-to-run package

* `engine/` - the portable Windows engine archive: launcher, resource guard, the seven-profile router configuration,
  OpenCode config, dependencies, licences. Quick start in `engine/README.md`; what was actually run on it in
  `engine/RELEASE-NOTES.md`.
* `model/` - the Hugging Face model card and SHA256 for the ready-to-run pack
  `looch/Qwen4-35B-A3B-UD-Q4_K_XL-Ada-v3` (38 071 502 743 bytes). The weights are not in this repository.

## Citation

If you use these measurements or profiles, cite the repository — `CITATION.cff` provides a
ready-made entry, and GitHub shows a "Cite this repository" button.

## Contributing

Corrections and additional measurements are welcome; see `CONTRIBUTING.md`. Commits need a DCO
sign-off (`git commit -s`). Contributions that contain code from projects without a licence cannot
be merged.

## Not affiliated

This project is not affiliated with, sponsored by or endorsed by the Qwen team, Alibaba, Unsloth,
Basalt, Basalt-Ada or Strata. "Qwen" is a trademark of its owner and is used descriptively only.

## Supporting the work

Everything here is free, MIT and without obligations. If it saved you time and you want to say so,
there is a tip jar:

- **Ko-fi** — https://ko-fi.com/zefstones

Support is voluntary. It buys nothing: no priority, no licence, support, SLA or influence over what
gets tested next. There is no paid tier, no plan and no reward.
