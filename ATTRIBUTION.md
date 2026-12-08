# Attribution and licences

Nothing in this package is claimed as original unless the row says so. Where a capability came from
the engine, the model or a third party, it is named and linked.

## Components

| Component | Origin | Licence | Included here? |
|---|---|---|---|
| **Basalt** engine (`jesdga95/basalt`) | upstream project, (c) 2026 Jesus Gulfo | MIT | No source; five patches against it |
| **Basalt-Ada** (`KurrynDev13/Basalt-Ada`) | MIT fork of Basalt by KurrynDev13: Ada Lovelace (`sm_89`) port at base commit `f6b27767`; source of the Ada kernels, elastic KV cache and `qwen4exp` geometry used here | MIT (the fork's `LICENSE` carries the upstream notice) | No source; the published engine build is based on it |
| **Strata** | upstream engine that Basalt forks, (c) 2026 Niko1221 and contributors | MIT | No |
| **Adamant** | MIT fork of Basalt; reference for the Ada placement work | MIT | No |
| **Qwen4-35B-A3B** | Alibaba Qwen | Apache-2.0 | No weights; link only |
| **UD-Q4_K_XL GGUF** | quantised by Unsloth (`unsloth/Qwen4-35B-A3B-GGUF`) | Apache-2.0 | No; conversion command only |
| **Qwen4 vision tower / MTP drafter weights** | part of Qwen4 | Apache-2.0 | No |
| **SmallTide** (`raspy135/SmallTide`) | third-party reference implementation | MIT | No; idea reference only |
| **loopedqwen** (`jasontitus/loopedqwen`) | third-party Looped-Qwen implementation, donor for our port | MIT | No; our port is described in `RESEARCH-RESULTS.md` section 2 and not published |
| **Seppia** | third-party project | **no licence file found in the repository** | **Nothing.** Link and description only: no code, no patch, no excerpt |
| **BF16 reference** (`jesdga/basalt-quality-v2`) | published by the Basalt author for fidelity scoring | no licence declared on the dataset card we read | No dataset files; aggregated metrics only, with the link |
| **Infernix, ggml, llama.cpp kernels** (inside Basalt) | their respective projects | MIT / Apache-2.0 as declared upstream | No |
| **MICRO-EVAL harness** (`micro_eval.py`) | **ours** | MIT | No. The case set contains the withheld `HOLDOUT` level, so only the protocol is described (`RESEARCH-RESULTS.md` section 1) |
| **Everything else in this package** (patches we wrote, router config, profiles, tools, docs) | **ours** | MIT (`LICENSE`) | Yes |

Large weights are not redistributed here: size (38 GB), and the pack is a derivative of an
Apache-2.0 model, so anyone may rebuild it from the publisher's files with the command in `INSTALL.md`.

## Capability by capability

| Capability | Where it comes from |
|---|---|
| Qwen4 architecture, 40 layers, 256 experts top-8, QSA sparse attention, GDN | **Qwen upstream** (model); implemented in the engine by **Basalt** |
| Basalt engine, `qwen4exp` model family support | **Basalt upstream** (MIT), reached here through **Basalt-Ada** |
| Ada Lovelace (`sm_89`) port, elastic KV cache, `qwen4exp` geometry, PLE streaming | **Basalt-Ada** fork by KurrynDev13 (MIT) |
| KV formats `int8`, `k8v4`, `q4_0`; 816/1 056 B per cell | **Basalt upstream** |
| Hybrid MTP drafting, `--spec N`, draft acceptance accounting | **Basalt upstream**; the width fix for Qwen4's MTP tensors is **ours** (`patches/004`) |
| Full-vocabulary drafter and the 2 048-entry proxy sidecar | **Basalt upstream** mechanism; the proxy size and the per-class `--spec` choice are outcomes of **our measurements** |
| Resident experts, expert cache, `--expert-cache` sizing | **Basalt upstream**; the sizes for 16 GB are **ours** (upstream mechanisms plus our placement profile) |
| PLE (per-layer embedding) direct I/O | **Basalt upstream** |
| HC8 (8-bit host cache for expert blocks) | **Basalt upstream** |
| Dynamic Vision (image handling, on demand) | **Basalt upstream**; enabling it in the FAST and BALANCED profiles is **ours** |
| Four reasoning-effort modes (OFF / LOW / MEDIUM / HIGH) | **Basalt upstream** prompt and effort handling; mapping them into the router profiles is **ours** |
| Automatic unload after idle, model load/unload on demand | **Basalt upstream** |
| Host-memory thresholds in the RAM guard (stop 3072 / warn 4096 / reserve 6144 MiB) | **ours** (`patches/003`); a change to upstream defaults, and optional |
| Seven-profile router (`router.json`) with per-profile context, KV, drafting, vision | **ours** |
| Grammar fix: control tokens constrained | **ours** (`patches/001`) |
| Grammar fix: nested object key order accepted | **adaptation of an upstream change**: PR [Basalt #1426](https://github.com/jesdga95/basalt/pull/1426) by wrongdoug (`6b49017`) is the any-order rule; our delta keeps per-key state so a repeated declared key is rejected, and limits the any-order path to nested objects with at most 4 declared fields (`patches/002`) |
| Harness `--format-recovery`, paired MICRO-EVAL protocol | **ours**; described in `RESEARCH-RESULTS.md` section 1, harness not published |
| 512K conversation state on SSD, 17.54 s restore | **combination**: upstream snapshot/restore mechanism, our policy and our verification run |
| 1M-token run, `q4_0`, 2 043 tok/s prefill | **our measurement** on upstream capabilities; no engine change was needed |
| Looped Qwen4 port to SM89 | **adaptation of a third-party donor** (`jasontitus/loopedqwen`, MIT): the port is ours, the idea and the adapters are theirs |
| Phase-Aware Sampling | **ours** (`patches/005`, research only), hypothesis and implementation |
| BF16 fidelity audit, KV precision study, all negative results | **ours** |

Where the table says "ours", it means "we wrote this change or made this measurement", not that the
underlying mechanism is ours.

## Copyright notices kept

* Basalt: MIT, (c) 2026 Jesus Gulfo. The patches are diffs against that work, distributed under the
  same MIT terms, with this notice.
* Basalt-Ada: MIT, by KurrynDev13, a fork of Basalt whose `LICENSE` carries the upstream notice,
  (c) 2026 Jesus Gulfo. The published engine build is based on it at commit `f6b27767`, identified
  by an internal technical audit; no cryptographic binary-to-source verification is claimed. Our
  changes on top of it are the patches under `patches/`, the launch profiles, the router
  configuration and the documentation.
* Strata: MIT, (c) 2026 Niko1221 and contributors.
* Qwen4-35B-A3B: Apache-2.0, Alibaba Qwen. Any redistribution of the pack or its derivatives must
  carry the Apache-2.0 notice; we redistribute neither.
* Unsloth GGUF: Apache-2.0 derivative of the above.
* loopedqwen: MIT, (c) its author; our port cites it.
* SmallTide: MIT, (c) its author; referenced, not copied.
* Nested-key-order fix: the any-order rule comes from Basalt PR #1426 by wrongdoug, MIT, commit
  `6b49017cc31ca217e5f2e92e4d843890a2b948e3`. `patches/002` is our adaptation of it, distributed
  under the same MIT terms and credited here. The control-token fix (`patches/001`) is our own.

If you believe a file here misattributes your work, open an issue and it will be corrected or removed.
