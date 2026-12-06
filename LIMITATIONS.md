# Limitations

Written down before anyone else discovers them the hard way.

## Evidence scope

* Everything here was measured on **one machine**: RTX 4060 Ti 16 GB, Ryzen 7 7800X3D, 32 GB DDR5,
  Windows 11, CUDA 13.0. No other GPU, driver, OS or RAM size was tested by us.
* The quality numbers come from **one published BF16 reference** and a fixed row slice: 648 rows
  over 27 conversations (short) and 96 rows over 4 conversations (13–21 K). They describe fidelity
  on that corpus, not on arbitrary work.
* Every long-context result is a **single end-to-end run** on one synthetic document. There is no
  repetition across documents, seeds or days. Treat 512K/1M as demonstrated-once capabilities.

## 1M context

* The passing runs used a short verification hint at the end of the request. Earlier attempts on the
  same document **failed** — the model produced the wrong key and no tool call.
* 768K–1M also produced tool-call conversion/delivery errors at `--spec 0` in other runs; the cause
  was not isolated to GQA, the speculative buffer or the pack.
* The evidence base is one document per attempt, ~525 s of prefill each, `q4_0` KV (the loosest KV
  format measured here), no drafting. It is not a reliability claim for a million tokens.
* `q4_0` costs measurably more fidelity than `k8v4` at long context (§6 of `BENCHMARKS.md`), so 1M
  runs are simultaneously the largest context and the least precise cache.

## Memory and placement

* The configuration assumes **32 GB of RAM**. The pack keeps ~10 GB of experts in page-locked host
  memory; with less RAM the planner refuses placements or thrashes.
* VRAM peaks near 14 GB with 14 900 MiB as the guard ceiling; a desktop compositor or a second
  application that allocates VRAM moves the expert cache out and slows decode.
* The host VMM mapping of the expert arena fails on this machine at load
  (`host VMM create at 14.00 of 15.02 GiB failed`); experts are exchanged over PCIe instead of
  zero-copy. It is non-fatal and was present in every measurement.
* SSD-state writes are large: 5 GB for a 512K session. We verified one write/restore cycle; the
  50 GB/day budget we discussed was never enforced as a quota, and the session directory is capped
  by disk, not by policy.

## Quality

* Numerical agreement with BF16 (KLD, top-1, PPL ratio) is **not** a percentage of retained
  intelligence. A KLD of 0.07 does not mean "93 % of the model".
* At long context all quantised KV formats lose ~6 pp of top-1 against `fp16`, but the lost rows are
  near-ties (reference confidence below 0.95) and different formats lose different rows. A wider
  value cache does not fix it — see `RESEARCH-RESULTS.md` §3.
* The first token of an answer is a low-confidence decision point: median reference probability
  0.49–0.83 against 0.999 elsewhere. Argmax flips there are expected under any quantisation,
  including `fp16`.

## Negative results, kept on purpose

* **Looped Qwen4 on SM89**: the port works, but no quality gain was confirmed on our configuration,
  and it costs extra compute. Patches are kept, the mode is not shipped.
* **Phase-Aware Sampling**: implementation and boundary fix work; stock and candidate scored the
  same (2/4 each) and the candidate was 1.4 % slower overall. Not enabled.
* **Draft vocabulary** (42.7 % of the vocabulary): measured harmful, refused.
* **`min_p=0.05` and a narrow LOW effort band**: no added correct answers, 80 % more time (min_p);
  a lost tool case (LOW). Closed on `QUICK`, not promoted.
* **KV `int8` as a quality upgrade over `k8v4`**: identical top-1 at 13–21 K, +29 % KV memory,
  12–19 % slower decode. Not adopted.

## Operational

* The router is a single-process, single-card setup. Concurrent requests are supported by the engine
  (`--parallel`), but every published number here is one request at a time.
* Idle unload is 600 s; the first request after an idle period pays the load (~13 s for this pack).
* We do not run a public service, accept donations, or promise fixes. Issues that require new CUDA
  kernels are out of scope for this record.
