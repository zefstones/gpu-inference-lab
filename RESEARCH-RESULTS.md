# Research results

Compressed records of four studies, including the ones that produced nothing. Method first, numbers
second, conclusion last.

## 1. MICRO-EVAL — a short, automatically checked task set

A small harness (`micro_eval.py`) that sends OpenAI-shaped requests to a running router and checks
the replies deterministically: exact value, valid JSON with required keys, a specific tool call with
its argument types, a correct multi-step patch. No human rating, no model judge, so two runs are
comparable and a failed run is reproducible.

* Levels: `QUICK` (10 cases, ~25 s), `STANDARD` (25 cases), `HOLDOUT` (withheld).
* Every case records `format_ok` separately from correctness, because "wrong answer" and "broken
  output shape" are different failures for an agent.
* Two scores are reported, not one: **Model Intelligence** (can it answer) and **Agent Intelligence**
  (can it call, nest, format and recover). A model that answers well and cannot emit a nested tool
  call is not usable as an agent, and averaging the two hides that.
* Paired protocol: the same seed set, the same sampling for both arms, one variable changed per run.
  Reported differences smaller than the spread of repeated identical runs (93.8 vs 97.0 tok/s for the
  same build) are not called improvements.
* `--format-recovery` is an opt-in repair pass for malformed tool JSON; every
  recovered case is counted in the summary (`recovered`) so a run cannot look better than it is.

The `HOLDOUT` level stays unpublished, with its cases and answers, so an independent party can still
score a build against something it has not seen. `QUICK` and `STANDARD` are in the harness.

## 2. Looped Qwen4 on SM89 — ported, no confirmed gain

The idea: feed a layer block's output back through it, training small adapters, to get more
compute-per-parameter out of a 3B-active MoE.

* **Port**: done. The donor implementation (`jasontitus/loopedqwen`, MIT) targets a different runtime;
  the recurrence was mapped onto Basalt's layer loop and the adapters converted into the pack.
* **T1/T2/T3**: T1 (one extra pass over a mid block) ran cleanly. T2 (two hooks) produced 4/8 on the
  paired task set. T3 (full recurrence) **completed no cases** within budget.
* **Result**: no confirmed quality gain on our configuration. The donor's own scorecard (29/60 vs
  40/60 on LiveCodeBench in its README, Hopper/FP8) did not reproduce here in either direction — we
  could not get T3 to finish, so the comparison has no data point.
* **Cost**: every extra pass multiplies prefill and decode latency on a card that is already
  bandwidth-bound. On 16 GB, the recurrence also competes with the expert cache for VRAM.
* **Kept**: the patch and the conversion notes (`looped-001/`), because the port itself is reusable.
  Not enabled in any shipped profile.

If someone with a 24–48 GB card and a trained adapter wants to re-test T3, the port is the part that
took the time; the experiment is open.

## 3. BF16 fidelity audit — what the quantisation actually costs

Teacher-forced evaluation against the published BF16 model, scored through the same decode path.
For every assistant token of every row we compare the engine's next-token distribution against the
reference's: mean KLD, exact top-1 agreement with the reference argmax, and the perplexity ratio of
the engine's distribution over the reference text. The teacher forcing removes sampling from the
comparison, so a difference is a model difference, not luck.

Short slice (648 rows, ≤800 tokens): `fp16` 0.0680 KLD / 94.75 % top-1 / 1.065 PPL ratio;
`k8v4` 0.0729 / 95.06 % / 1.075; `q4_0` 0.0815 / 94.75 % / 1.091.

Long slice (96 rows, 13–21 K): `fp16` 0.1447 / 94.79 %; `int8` 0.1142 / 88.54 % / 1.144;
`k8v4` 0.1539 / 88.54 %; `q4_0` 0.1670 / 89.58 %.

Three things fell out of it:

1. **Long context costs more than quantisation.** The same `fp16` cache goes from 0.068 to 0.145 KLD
   just by moving to 13–21 K tokens. Anyone tuning KV formats at 8K is optimising the wrong term.
2. **A wider value cache does not buy accuracy.** `int8` (1 056 B/cell) has *lower* KLD than `k8v4`
   (816 B/cell) at long context but the same top-1 (88.54 %), while costing 29 % more KV memory and
   12–19 % decode speed. KLD and argmax agreement disagree; we report both and ship `k8v4`.
3. **The first token of an answer is the weak point.** Its median reference probability is 0.49–0.83,
   against 0.999 for tokens inside the answer. All observed argmax flips against `fp16` are there or
   on other low-confidence rows (reference p < 0.95); the flips are a coin toss between near-ties,
   and different KV formats flip different rows (union 11, intersection 1, out of 96).

We do **not** convert these numbers into "retained intelligence". They bound divergence on one
corpus under one prompt distribution.

## 4. Phase-Aware Sampling — implemented, no advantage

Hypothesis: reasoning and answer phases want different temperatures, so switch temperature at the
phase boundary instead of using one sampler for the whole reply.

* **Implementation**: a sampler wrapper that detects the phase transition and swaps the temperature
  and top-p at the boundary.
* **Bug found and fixed**: the speculative window straddled the phase boundary, so drafts accepted
  before the switch were scored under the new temperature. Fixed by closing the window at the
  boundary. This is worth having regardless of the hypothesis.
* **Result**: 4 paired tasks, stock 2/4 in 742.69 s (63.15 tok/s) and candidate 2/4 in 752.88 s
  (63.25 tok/s) — same score, 1.4 % more wall time. Four tasks cannot resolve a small effect; they
  can rule out a large one, and there is no large one.
* **Status**: patch kept (`phase-aware-001/phase-aware.patch`), not enabled. Re-testing needs a
  larger paired set, not a better implementation.

## 5. Two grammar fixes that are worth upstreaming

Both were found by an agent loop failing in a way that looked like a model failure.

* **Control tokens in the grammar**: the grammar constrained visible tokens but not the control
  tokens that end a tool call, so a run could satisfy the grammar and still never close the call.
  Fix: constrain the control-token set as part of the grammar (`patches/001`).
* **Nested object key order**: the grammar emitted keys of a nested object in declaration order, so a
  schema that declared `second` before `first` produced `{"second": …, "first": …}` while the model
  intended the other order, and the validator rejected a semantically correct call. Upstream PR
  [#1426](https://github.com/jesdga95/basalt/pull/1426) (wrongdoug) addresses exactly this, and
  `patches/002` is our adaptation of it, not our invention: the donor accepted a repeat of an
  optional key already given, so our version keeps state per declared key and bounds the any-order
  path to nested objects with at most 4 declared fields. After the fix, the live nested call
  `{"details": {"second": "a", "first": 1, "note": true}}` passes with `finish_reason=tool_calls`.

Neither fix changes model quality; both remove a class of spurious failure that used to be attributed
to the model.
