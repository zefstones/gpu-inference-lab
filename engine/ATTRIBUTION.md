# Attribution and provenance

One rule: something is ours only when we made it. Everything else is named with its author and licence.

## Components

| Component | Author / origin | Licence | In this package |
|---|---|---|---|
| Basalt-Ada 0.5.7 (`bin\basalt.exe`, `serve\`, `tools\`) | MIT fork of Basalt by KurrynDev13 - https://github.com/KurrynDev13/Basalt-Ada, base commit `f6b27767fd4d04d6336fcb8596477fc5be25007d`; upstream Basalt, (c) 2026 Jesus Gulfo - https://github.com/jesdga95/basalt | MIT (`LICENSES\BASALT-MIT.txt`, `LICENSES\BASALT-ADA-NOTICE.txt`, notices in `BASALT-THIRD-PARTY.txt`) | Yes, binary and Python server tree; the Ada port, its kernels and the elastic KV cache come from that fork |
| Grammar fix: control tokens constrained | Our diagnosis and patch (`patches/001` in the research repository) | MIT | Yes, compiled into the binary |
| Grammar fix: nested tool-call keys in any order | **Adapted from upstream PR [Basalt #1426](https://github.com/jesdga95/basalt/pull/1426) by wrongdoug** (commit `6b49017`). The any-order rule is theirs; our delta keeps per-key state so a repeated declared key is rejected and limits the any-order path to nested objects with at most 4 declared fields | MIT | Yes, compiled into the binary |
| Qwen4-35B-A3B weights | Qwen team, Alibaba (base model) | Apache-2.0 | Yes, inside the pack |
| UD-Q4_K_XL quantisation | Unsloth - https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF, revision `85a51187d937d87d799be9a10fa30732ee31432c` | Apache-2.0 | Yes, inside the pack |
| MTP head | Qwen4's own MTP block, 31 tensors, taken from the BF16 checkpoint and verified shape by shape (31/31) | Apache-2.0 | Yes, `mtp/*` sections |
| PLE (per-layer embeddings: `ple`, `ple_conv`, `ple_key`, `ple_norm_*`, `ple_value`) and the `hc8` block | Qwen4's own tensors, carried through the same conversion from the same GGUFs | Apache-2.0 | Yes, inside the pack |
| Vision tower (`vision/mmproj`, 902 821 632 bytes) | Qwen4's own mmproj, clip GGUF v3, 334 tensors, `clip.projector_type=qwen3vl_merger`; extracted byte-for-byte from a published Basalt-format pack | Apache-2.0 | Yes |
| `vision/text_vocab` | Built locally by the Basalt converter from the same GGUFs, so the image markers use this pack's own tokenizer | Apache-2.0 (derived) | Yes |
| Pack format, converter (`convert.py --compat-bf16 --no-vision`) | Basalt project | MIT | Conversion done here; converter not shipped |
| Expert placement profile `profiles\qwen4-41x256.prof` | Learned here by the engine on this machine (41 experts x 256, 8 workers, 32 GB RAM) | MIT | Yes |
| `profiles\qwen4exp-40x256-upstream.prof` | Upstream Basalt placement for `qwen4exp`, used unchanged by `Qwen4-HYBRID-32K` | MIT | Yes |
| Router configuration, seven profiles, thresholds | Ours, from the measurements in the research repository | MIT | Yes |
| `start.ps1`, `setup.ps1`, `guard.py`, `opencode.json` | Ours, written for this package | MIT | Yes |

The binary was traced to Basalt-Ada at the commit above by an internal technical audit of the build.
No cryptographic binary-to-source verification is claimed, and nothing beyond the licences named in
the table is asserted about that fork.

## What is ours in the numbers

The measurements in `README.md` are ours: made here, on the machine named there, with the engine and the pack in this
package. They are not the upstream project's numbers and they are not a benchmark suite; conditions and raw results
are in the research repository (`BENCHMARKS.md`, `MEASUREMENTS-*.md`, `ultra-*/REPORT.md`).

The weight quality is not ours. It is Qwen4 as quantised by Unsloth; our fidelity audit (teacher-forced comparison
against the published BF16 reference) is in the research repository and shows how far the pack drifts from BF16, not
how good the base model is.

## What is deliberately absent

* We did not train, fine-tune or merge anything. There is no "our model".
* The Looped-Qwen4 port, the Phase-Aware sampler and the MICRO-EVAL harness are research artifacts; they are not in
  this package and no claim from them is repeated here.
* The Seppia project is referenced in the research notes but nothing from it is included: its repository carried no
  licence file, so it cannot be redistributed.
* No part of the owner's private lab (paths, telemetry, colony integration, session history) is included.
