# Contributing

Thanks for looking. This repository is a research record: it documents what was measured on one
machine, including what did not work. Corrections and additions that make it more accurate are
welcome. Changes that turn it into a product proposal are not the goal here.

## Before you open a pull request

1. **Check provenance.** If your change contains code, configuration or data from another project,
   name it and state its licence in the PR description. Contributions containing code from projects
   without a licence cannot be merged, regardless of intent.
2. **Do not include model weights.** Weights are not distributed here.
3. **Report measurements, not impressions.** A performance claim needs: hardware, engine build,
   pack, context, KV type, drafting setting, prompt source and the exact command. Numbers without
   that are treated as anecdote.
4. **Keep the attribution intact.** If your change touches `patches/002`, the credit to Basalt PR
   #1426 by wrongdoug (`6b49017`) must stay. If your change touches engine build instructions, the
   engine provenance in `NOTICE` must stay accurate.

## Licence of contributions

This repository is MIT. By submitting a contribution you agree that it is licensed under the MIT
terms in `LICENSE`, and you confirm you have the right to license it that way. You keep the
copyright to your contribution; nothing here transfers ownership.

## Developer Certificate of Origin (DCO)

Every commit must be signed off. This certifies that you wrote the change, or that you have the
right to submit it under the project licence. It is a statement about provenance, not a copyright
assignment.

Add the line with:

    git commit -s

which appends:

    Signed-off-by: Your Name <you@example.com>

By signing off you certify the Developer Certificate of Origin 1.1
(https://developercertificate.org/). PRs whose commits are not signed off will be asked to amend
before review.

## What review looks like

- One concern per PR. A patch fix and a documentation rewrite are two PRs.
- Expect questions about *how* a number was produced, not only about the number.
- Negative results are accepted and published. "It did not work, here is the evidence" is a valid
  contribution.
- There is no support commitment for community PRs and no response-time guarantee. Reviews happen
  when they happen.
- Nothing in this file creates an obligation to merge, to respond by a certain date, or to provide
  support of any kind.

## If a future component is licensed differently

The MIT repository stays MIT. A future, separately distributed component is closed source and
licensed individually; it is developed separately and does not accept contributions through this
repository.

## Security and licensing mistakes

If a file here misattributes your work or includes something it should not, open an issue. It will
be corrected or removed.
