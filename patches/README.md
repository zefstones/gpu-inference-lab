# Patches

Plain unified diffs against the Basalt engine at commit
`f6b27767fd4d04d6336fcb8596477fc5be25007d` (version 0.5.7). Line endings are LF; the files they touch
are LF as well.

| File | Files touched | Why | Apply? |
|---|---|---|---|
| `001-grammar-control-tokens.patch` | `src/program/grammar/guard.cpp` | constrain the control tokens that close a tool call, so a grammar cannot be satisfied without closing it | **yes** — this is the fix that made tool calls reliable |
| `002-grammar-nested-key-order.patch` | `src/program/grammar/schema_convert.cpp`, `schema_internal.hpp` | accept nested object keys in any order (adapted from upstream PR #1426), stop when all required keys are present | **yes** — semantically correct calls used to be rejected |
| `003-host-memory-thresholds.patch` | `src/program/serve/runtime.cpp`, `src/platform/memory.cpp` | host-memory stop 3 072 / warning 4 096 MiB instead of the engine defaults | optional; it is a 32 GB decision |
| `004-converter-mtp-widths.patch` | `tools/convert/model_sections.py` | convert Qwen4's MTP tensor widths correctly | only if you convert the pack yourself |
| `005-phase-aware-sampling.patch` | `src/program/serve/batch_round.cpp`, `src/models/qwen4exp/serve/qfn_decode.cpp` | temperature switch at the reasoning/answer boundary, and closing the speculative window there | research only; the experiment found no score gain |

Provenance of 002: the any-order rule is not ours. It is Basalt PR #1426 by wrongdoug (commit
`6b49017`), which marks nested tool-call objects `keys_any_order`. In isolation the donor patch
accepted a repeat of an optional key that had already been given, so our adaptation keeps state per
declared key (duplicates rejected) and leaves schemas with more than 4 declared fields on the old
path. `docs/BASALT-MAINTAINERS.md` says the same thing to the maintainers.

Verified: each of 001, 002, 003 and 005 `git apply --check`s cleanly on that commit, and 004 applies
in reverse there (the tree we converted from already carried it). Nothing beyond `--check` was
verified in a pristine copy — the build we ran was on our own tree.

## Applying

```sh
sh ../tools/apply-patches.sh /path/to/basalt          # 001-003
sh ../tools/apply-patches.sh /path/to/basalt --all    # 001-005
# or by hand:
git -C /path/to/basalt apply /path/to/001-grammar-control-tokens.patch
```

If a patch reports a conflict, the checkout is not at the base commit. `git apply -3` often resolves
it; otherwise the hunks are small enough to move by hand — `002` adds one function and one branch.

## Not included

* **The Looped-Qwen4 port.** It is built on a donor implementation (`jasontitus/loopedqwen`, MIT) and
  the port patch is kept with the research notes rather than published as a standalone change; the
  experiment showed no confirmed gain on this configuration, so it is not worth carrying in a public
  patch set. `RESEARCH-RESULTS.md` §2 describes what was done.
* **The MICRO-EVAL harness.** Its case set includes the withheld `HOLDOUT` level, so neither the
  harness nor the cases are published. The protocol is described in `RESEARCH-RESULTS.md` §1 and can
  be rebuilt from that.
