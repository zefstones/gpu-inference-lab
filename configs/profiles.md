# The seven profiles

All seven point at the same pack. Their contexts differ, so each one is a different KV allocation at
load time; switching profiles in the router evicts and reloads the model (~13 s on this machine).

| Profile | Context | KV | `spec` | Vision | What it is for |
|---|---:|---|---:|---|---|
| `Qwen4-FAST` | 16 384 | `int8` | 2 | dynamic | lowest latency per request; chat, short agent turns |
| `Qwen4-BALANCED` | 32 768 | `k8v4` | 8 | dynamic | the default; best decode per byte at moderate context (§2 of `BENCHMARKS.md`) |
| `Qwen4-LONG` | 262 144 | `k8v4` | 4 | off | whole-repository or long-document work |
| `Qwen4-ULTRA-512K` | 524 288 | `k8v4` | 0 | off | 512K documents **with** conversation state on disk |
| `Qwen4-ULTRA-768K` | 786 432 | `q4_0` | 0 | off | experimental; no state persistence |
| `Qwen4-ULTRA-1M` | 1 048 576 | `q4_0` | 0 | off | experimental 1M run (§5 of `BENCHMARKS.md`) |
| `Qwen4-HYBRID-32K` | 32 768 | `k8v4` | 2 | off | smaller expert cache (3 800 MiB) for a busier desktop |

## Why these values

* **`k8v4` above 32K, `int8` below it.** `k8v4` uses 816 B per cell against 1 056 B for `int8`, so a
  512K conversation fits where `int8` would not; at 8K the extra prefill cost of `k8v4` is not worth
  the space, and `int8` measures faster there.
* **Drafting depth follows the workload.** JSON and tool arguments draft well and gain from `spec 8`;
  code and prose peak at `spec 2`–`3` and get *slower* deeper (85.0 tok/s at `spec 8` against 99.6 at
  `spec 2` for code). `LONG` uses 4, the ULTRA profiles use 0 — drafting at 512K+ wastes VRAM that
  the KV cache needs and did not pay for itself.
* **`q4_0` only where nothing else fits.** It is the least faithful format measured here; at long
  context it also loses more top-1 than `k8v4` (§6 of `BENCHMARKS.md`). 768K and 1M exist because
  people asked whether it can be done, not because it is the recommended way to work.
* **`spec 0` on the ULTRA profiles is deliberate.** The 512K and 1M runs have no speculative buffer
  at all; that is the configuration the published numbers were measured in.

## The `expert-profile` files

`.prof` files describe the expert topology the planner lays out (41 × 256 for this model). The engine
writes them; they are machine-generated and not shipped here. If the file is missing, delete the
`expert-profile` key and the planner derives the layout itself — the HYBRID profile's
`expert-cache` / `resident-budget-gib` numbers are then the only placement hints that apply.

## What to change first on a different card

1. `vram-reserve-mib` (2 304 here) — raise it on a card with a desktop attached, lower it on a
   headless one.
2. `expert-cache` in `Qwen4-HYBRID-32K` — the single number that trades VRAM for experts per layer.
3. `ram-reserve-mib` (6 144) — leave it alone unless the machine has more than 32 GB; the guard's job
   is to keep the desktop alive, and the defaults in `patches/003` were chosen for exactly 32 GB.
