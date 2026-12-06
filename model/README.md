---
license: apache-2.0
base_model: Qwen/Qwen4-35B-A3B
pipeline_tag: text-generation
tags:
  - qwen4
  - moe
  - basalt
  - 4-bit
  - quantization
  - consumer-gpu
  - nvidia-ada
  - long-context
language:
  - multilingual
---

# Qwen4-35B-A3B UD-Q4_K_XL - ready-to-run pack for Basalt (Ada, 16 GB)

A **converted, quantised, ready-to-run weight pack** for the [Basalt](https://github.com/jesdga95/basalt) engine,
prepared so that one consumer Ada card (RTX 4060 Ti 16 GB) can serve Qwen4-35B-A3B with 16K to 1M context.

**This is not a new model.** We did not train, fine-tune, merge or re-quantise anything. The weights are Qwen4-35B-A3B
as quantised by Unsloth (UD-Q4_K_XL), with Qwen4's own MTP head and vision tower, converted into the Basalt pack
format. **It is also not a universal GGUF**: it loads in Basalt, not in llama.cpp or other GGUF runtimes.

* File: `Qwen4-35B-A3B-UD-Q4_K_XL-v3.basalt`
* Size: **38 071 502 743 bytes** (35.46 GiB), one file, 17 sections
* SHA256: `9853A63C06722DD7D2E62D87670207D07086FCBB4B5F54B91280CD7CAFFA0733`
* Format: Basalt pack v2 (tokenizer, dense, experts, gguf bridge, MTP, HC8, vision, meta)

## Quick start

1. Install the engine: `gpu-inference-lab-engine-win-x64-cuda13-v1.zip` from
   [github.com/zefstones/gpu-inference-lab/releases](https://github.com/zefstones/gpu-inference-lab/releases),
   unpacked to a folder of your choice.
2. Put this pack in that folder's `models\`.
3. `.\setup.ps1` once (needs network; installs the server's Python packages into `runtime\venv`).
4. `.\start.ps1`, then connect an OpenAI-compatible client to `http://127.0.0.1:18246/v1`.

Requirements and troubleshooting: the engine archive's `README.md` and `DEPENDENCIES.md`. Nothing is compiled and
nothing is converted on your side.

## The seven profiles

One pack, seven configurations (context, KV cache type, MTP depth, vision). The engine loads one at a time, on demand.

| Profile | Context | KV | MTP | Vision | Measured on the reference machine |
|---|---:|---|---:|---|---|
| `Qwen4-FAST` | 16 384 | int8 | 2 | dynamic | 99.6 tok/s decode (code), 99.5 (JSON), 91.5 (Russian prose) |
| `Qwen4-BALANCED` | 32 768 | k8v4 | 3 | dynamic | 114.3 tok/s decode (JSON), 102.3 (agentic) |
| `Qwen4-LONG` | 262 144 | k8v4 | 4 | off | 42.1 tok/s on a 261 916-token prompt |
| `Qwen4-ULTRA-512K` | 524 288 | k8v4 | 0 | off | cold 523 710 tokens: 233.89 s; state save 5.01 GB / 2.43 s, restore 1.47 s, repeat 17.54 s |
| `Qwen4-HYBRID-32K` | 32 768 | k8v4 | 2 | off | 74.3 tok/s decode, 18.91 s tool audit |
| `Qwen4-ULTRA-768K` | 786 432 | q4_0 | 0 | off | **experimental**: 785 904 tokens, prefill 2 290.5 tok/s, 354.58 s |
| `Qwen4-ULTRA-1M` | 1 048 576 | q4_0 | 0 | off | **experimental**: 1 048 045 tokens, prefill 2 043.3 tok/s, 525.25 s |

Reference machine: RTX 4060 Ti 16 GB, Ryzen 7 7800X3D, 32 GB DDR5, NVMe SSD, Windows 11, driver 616.64. Single
machine, mostly single end-to-end runs. These are not promises for other hardware, other prompts or other builds.

## Provenance

| Part of the pack | Origin | Licence |
|---|---|---|
| Transformer weights | Qwen4-35B-A3B, Qwen team (Alibaba) | Apache-2.0 |
| Quantisation (UD-Q4_K_XL) | [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF), revision `85a51187d937d87d799be9a10fa30732ee31432c` | Apache-2.0 |
| MTP head | Qwen4's own MTP block, 31 tensors from the BF16 checkpoint, verified shape by shape | Apache-2.0 |
| PLE (per-layer embeddings) and `hc8` | Qwen4's own tensors, carried through the same conversion | Apache-2.0 |
| Vision tower (`vision/mmproj`) | Qwen4's own mmproj (clip GGUF v3, 334 tensors), extracted byte-for-byte | Apache-2.0 |
| `vision/text_vocab` | Rebuilt from the same GGUFs so image markers use this pack's tokenizer | Apache-2.0 |
| Pack format and converter | Basalt project, converter `convert.py --compat-bf16 --no-vision` | MIT |

The conversion is lossless with respect to the quantised source: the pack stores the same quantised tensors the
GGUF carries, in the layout Basalt reads. A teacher-forced fidelity audit against the published BF16 reference is in
the research repository; it measures drift from BF16, not model quality.

## Hardware

* NVIDIA Ada, **16 GB VRAM** (the measured card). Less will not hold the experts; more was not tested.
* **32 GB system RAM**; the engine reserves 6 GiB and the launcher stops the server below 3 GiB free.
* **~45 GB free disk** for the pack, plus up to 16 GB for parked 512K conversations.
* Windows 11 x64, CUDA 13 user-mode libraries, Microsoft VC++ 2015-2022 x64, Python 3.12+.
* A system-managed pagefile. Do not disable it.

## Limitations

* 768K and 1M are experimental. Tool-call delivery errors appeared in this work; a short reminder in the prompt is
  what made the measured runs pass. One repeat at 768K differed from the cold answer by a single character.
* 512K disk-state continuation was proven once, end to end, on a synthetic task.
* MTP drafting speed depends on content; the profile depths are the measured best per context, not a guarantee.
* Concurrency is 1: a second parallel request does not fit 16 GB.
* Vision is enabled on `Qwen4-FAST` and `Qwen4-BALANCED` (about 2% decode cost) and off on the long profiles.
* The Basalt engine build used here is a specific commit plus two grammar patches; another build is a different
  program and may give different numbers.

## Licence and attribution

The weights and this converted pack are distributed under the **Apache License 2.0** (see `LICENSE`), following
Qwen4 and Unsloth. The Basalt engine and its converter are MIT, (c) 2026 Jesus Gulfo. Qwen4 is by the Qwen team,
Alibaba; the quantisation is by Unsloth; the conversion, the engine patches, the profiles and the measurements are
ours. Nothing in this repository claims authorship of Qwen4, Unsloth's quantisation or Basalt.

Research repository with the measurements, the negative results and the patch provenance:
[github.com/zefstones/gpu-inference-lab](https://github.com/zefstones/gpu-inference-lab).
