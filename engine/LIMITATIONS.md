# Known limitations

Written down before anyone downloads 38 GB.

## Verified and what it means

* One machine: RTX 4060 Ti 16 GB, Ryzen 7 7800X3D, 32 GB DDR5, NVMe SSD, Windows 11, driver 616.64. No other GPU,
  driver or OS was tested. A 24 GB card will run it, but nothing here was measured there; a 12 GB card will not.
* One engine build, one pack, one quantisation. Another build of Basalt, another quantisation or another pack is a
  different program with different numbers.
* Speeds are medians of a few runs or single end-to-end runs on our own workloads, not a benchmark suite. They are
  not promised for your prompts: decode speed depends on the content, and prefill dominates at long context.
* 512K disk state was proven end to end **once** on a synthetic task (523 710 tokens, save 5.01 GB, restore 1.47 s,
  repeat 17.54 s). One pass is not a reliability claim. The 16 GB session budget is a setting, not a guarantee about
  your SSD's free space.
* 768K and 1M are **experimental**. Both produced tool-call delivery errors during this work; both passed only when
  the request carried a short reminder about the expected call. A repeat on 768K once differed from the cold answer
  by a single character. If exact reproduction matters, use `Qwen4-ULTRA-512K` or `Qwen4-LONG`.
* MTP drafting is content dependent: measured accepted drafts and speeds differ per class (code, Russian prose, JSON,
  agentic), and the best depth differs too. The profile depths (2, 3, 4) are the measured best on each profile's
  context, not a guarantee for every prompt.
* Vision works on `Qwen4-FAST` and `Qwen4-BALANCED` (`dynamic`: the encoder borrows expert-cache slots, so it holds
  no VRAM at rest) at a measured cost of about 2% decode speed. `Qwen4-LONG` and the ULTRA profiles keep it off,
  because no long-context arm was measured with the projector pinned.
* `Qwen4-HYBRID-32K` changes expert placement, which changes the numerical path: the same prompt can produce
  different text from `Qwen4-BALANCED`.
* Concurrency is 1. A second parallel request does not fit 16 GB; the router is configured `parallel: 1` and that is
  a limit, not a bug.

## Not verified at all

* **This package was not built from scratch by a third party.** It was assembled from the working tree that produced
  the measurements; the launcher, guard and configuration were exercised on our machine (see the release notes for
  exactly what was run). A clean-machine install by someone else has not happened.
* No Windows Sandbox or virtual-machine run with GPU access. Sandbox has no CUDA, so GPU inference cannot be verified
  there; only offline completeness and path handling were checked there.
* No test on a machine without the owner's pagefile size, driver version or Windows build.
* No long-run stability test of this exact launcher: the guard, the router autostart, session parking and the SSD
  state were exercised in the research environment, not for days from this archive.
* No anti-virus, EDR or corporate policy testing. The binary is unsigned: expect a SmartScreen prompt, and verify the
  SHA256 in `checksums/` before running it.

## Security boundaries

* The server listens on `127.0.0.1` only and has **no API key**. That is safe on loopback and unsafe the moment it is
  exposed: do not set `host` to `0.0.0.0`, do not port-forward it, do not put it behind a proxy without a key.
* The engine runs with your user's rights. It reads image and PDF files you send it. Do not point it at files you
  would not hand to a local program.
* The guard stops the engine on memory, commit and GPU temperature limits. It does not protect you from a bad prompt,
  a huge context that takes ten minutes, or your own SSD filling up with parked 512K sessions (`sessions\`).
* CPU temperature is not monitored unless you install a separate trusted sensor yourself (`DEPENDENCIES.md`).

## Research that did not become a feature

DFlash2, SealKV, NVFP4 KV, Looped-Qwen4, the Phase-Aware sampler and the MICRO-EVAL harness were evaluated and are
**not** in this package: they either failed to reproduce a gain, need work that was not done, or cannot be
redistributed. The negative results are published in the research repository rather than quietly dropped.
