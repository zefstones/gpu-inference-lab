**Title:** Qwen4-35B-A3B on one 16 GB 4060 Ti: 66 tok/s at 8K, 47 tok/s at 256K, and a 512K context that reopens in 17 seconds

**Body:**

I spent a while getting a 35B MoE (Qwen4-35B-A3B, UD-Q4_K_XL, ~38 GB pack, 3B active) to behave on a
single RTX 4060 Ti 16 GB with 32 GB of RAM, using the Basalt engine (0.5.7) built for Ada `sm_89`.
Sharing the configuration, the patches and — as importantly — the things that did not work.

**The setup:** 4060 Ti 16 GB, 7800X3D, 32 GB DDR5, Windows, CUDA 13.0. Experts are spread over VRAM
and page-locked host memory; decoding does not touch the SSD.

**What it does (each number from its own run, not one mega-configuration):**

* 8K, `int8` KV, no drafting: **65.7 tok/s** decode, 3 214 tok/s prefill
* 32K, `k8v4`: **58.6 tok/s**
* 256K, `k8v4`: **46.9 tok/s** (2 683 tok/s prefill, ~98 s to ingest)
* 8K with the MTP drafter: **99.6 tok/s** on code at `spec 2`, **114.3 tok/s** on JSON at `spec 3`
* 512K, `k8v4`, snapshot on disk: cold run 233.89 s, then unload → reload → **17.54 s** for the same
  task (5 GB state restored, TTFT 12.2 s, 40.8 tok/s decode)
* 1M, `q4_0`: 1 048 045 tokens in one request, 2 043 tok/s prefill, 525 s, correct tool call — with a
  hint, **one** document, and earlier attempts on it failing. Treat it as a demo, not a guarantee.

**The interesting bits for other people tuning this model:**

1. Drafting depth should follow the workload. JSON loves `spec 8`; code gets *slower* there (85 vs
   99.6 tok/s). One global "best spec" does not exist.
2. `k8v4` (816 B/cell) beats `int8` (1 056 B/cell) on decode from 32K up, and is what makes 512K fit.
   Below 32K, `int8` is faster.
3. Long context costs more fidelity than quantisation does: the same `fp16` cache goes from 0.068 to
   0.145 mean KLD between ~800-token and 13–21K contexts, while swapping KV formats moves it 0.01.
4. Two "model is dumb" failures were grammar bugs. Control tokens were not constrained, so the call
   never closed (our fix). Nested object keys were emitted in declaration order, so a correct call got
   rejected (upstream PR #1426; I adapted it, because the donor accepted a repeated key).

**What did not work** (also in the repo, because negative results are results):

* Looped Qwen4 ported to SM89 — it runs, but no confirmed quality gain here, and extra compute.
* Phase-Aware Sampling — same score as stock (2/4), 1.4 % slower.
* A 42.7 % draft vocabulary — measurably harmful.
* `min_p=0.05` — no extra correct answers, 80 % more time.
* `int8` KV as a quality upgrade — identical top-1 at long context, 29 % more memory.

**Caveats:** one GPU, one driver, one model, mostly single end-to-end runs for the long-context work.
Quality numbers are teacher-forced agreement with a published BF16 reference (648 short rows, 96 rows
at 13–21K), which bounds divergence — it is not a "percent of intelligence retained". Nothing is
verified on another Ada card.

Everything is patches, a router config, and documentation; no weights are redistributed (Qwen4 is
Apache-2.0, the pack is rebuilt from Unsloth's GGUF with the converter command in INSTALL).
It is a research record, not a product — I will not be running support for it.

Repo: https://github.com/zefstones/gpu-inference-lab. If you have a 16 GB Ada card and ten minutes, `tools/measure.py` gives a comparable
number; I would like to know how far it travels.
