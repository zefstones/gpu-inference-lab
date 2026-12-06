# Invitation: test this on your Ada card

Everything in this package was measured on **one** card (RTX 4060 Ti 16 GB), one driver (CUDA 13.0),
one OS (Windows 11) and one RAM size (32 GB). The interesting open question is how much of it travels.

## What would help most

| Card | Why it is interesting |
|---|---|
| RTX 4060 Ti **Super** 16 GB | same VRAM, newer silicon: should reproduce closely |
| RTX 4070 Ti Super 16 GB | more bandwidth per SM, same capacity — the decode ceiling should move |
| RTX 4080 / 4080 Super 16 GB | the "16 GB but fast" case: does the expert cache or the PCIe link become the limit? |
| RTX 4070 / 4070 Super 12 GB | 12 GB: does the placement profile still fit, and at what context? |
| RTX 4090 24 GB | mostly a sanity check that the numbers scale and nothing was tuned around 16 GB |
| RTX 3090 / A6000 (Ampere) | not Ada: needs a rebuild for `sm_86`, and a different answer is a useful answer |

## The short protocol (about ten minutes, no long tests)

1. Build from `INSTALL.md`, with patches `001`–`003` applied and `-DCMAKE_CUDA_ARCHITECTURES=89`
   (use `86` for Ampere, and report it as such).
2. Use `configs/router.example.json` unchanged except `model`; keep the pack identical
   (UD-Q4_K_XL v3, sha256 `9853A63C…FA0733`). A different quantisation makes the numbers incomparable.
3. Run three measurements, one request at a time:
   ```sh
   python tools/measure.py --model Qwen4-FAST --tokens 128
   python tools/measure.py --model Qwen4-BALANCED --tokens 128
   python tools/measure.py --model Qwen4-BALANCED --tokens 128
   ```
   The third one is not a mistake: the duplicate is how we separate real differences from run-to-run
   noise (93.8 vs 97.0 tok/s on identical builds).
4. If you want to test the disk-state result, do it on a **copy** of a document you own, with
   `Qwen4-ULTRA-512K`, and report the snapshot size, the restore time and the TTFT.

## What to report

* GPU model, VRAM, driver, CUDA version, CPU, RAM size and speed, OS build.
* Engine commit + which patches applied; pack sha256; `kv`, `spec`, `max-context`, request count.
* TTFT, prefill tok/s, decode tok/s — the `measure.py` output as-is.
* Anything that failed: OOM at load, a refusal from the planner, tool calls not closing, a crash.

Please do not report a merged "best of" number. One configuration per row, as in `BENCHMARKS.md`.

## What we already know will differ

* **Under 32 GB of RAM** the expert placement changes and the decode numbers do not hold.
* **A different quantisation** (including the ready-made NVFP4 pack) is a different model for these
  purposes; its numbers are its own.
* **Ampere and older** need `-DCMAKE_CUDA_ARCHITECTURES` changed; nothing here was tuned for them.
* **Linux** was not tested at all. If you build there and it works, that is new information.

## What we will do with the results

Publish them as reported, next to ours, with the configuration that produced them — including the ones
that do not reproduce. There is no support commitment attached to this: it is a research record, and a
result that contradicts ours is more useful than one that agrees.
