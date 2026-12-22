# Multi-Model-Deliberation-Platform

Reference implementations and conformance suites for the platform's two core
verification kernels.  Everything here is deterministic, dependency-light, and
verified against adversarial fixtures — no model calls are made.

## `t04/` — Objection Admissibility / Adversarial Flood

A budgeted objection kernel with two reference configurations:

* **NAIVE** — dedup keeps the first submitter, no examination requirement,
  plain FIFO queue, budget-exhausted objections are "refuted".
* **FAIR** — duplicate submissions endorse the first, only *sustained*
  objections block, round-robin queue across endorser principals,
  budget-exhausted objections become "unresolvable" (never refuted).

Run the conformance suite:

```
python3 -m t04.cli
```

Result under the standard adversarial scenario (front-run squat + vague flood
+ well-formed flood, budget=20):

| config | score | discriminating result |
|--------|-------|-----------------------|
| NAIVE  | 4/8   | fails C3, C4, C5, C6 (squat withdrawn, flood refuted) |
| FAIR   | 8/8   | valid objection sustained, blocks root, flood does not block, no refutes |

Tests: `python3 -m unittest tests.test_t04`

## `t06b/` — Extraction Contract (T06B-EXTRACTION-1)

JSON Schema delivery contract plus structural validation layers (A/B/C), a
semantic comparator (E), contract fixtures (K), reported-speech fixtures (R)
and semantic-rule fixtures (U).  Generated deterministically by
`t06b/gen.py` (no model calls).

Artifacts: `schema.json`, `schema.draft07.json`, `fixtures.json`,
`expected-results.json`, `protection-discovery.json`, `known-limitations.json`,
`test-manifest.json`.

Regenerate / verify byte-identity with the authoring-time artifacts:

```
python3 t06b/gen.py --verify
```

Tests: `python3 -m unittest tests.test_t06b`

## Repository layout

```
t04/          kernel.py, suite.py, cli.py, __init__.py   (objection kernel)
t06b/         gen.py + 7 generated contract artifacts     (extraction contract)
tests/        test_t04.py, test_t06b.py                   (conformance tests)
gen_t06b.py   (not present — generation lives in t06b/gen.py)
```

## Status

The contract schema is `NOT FROZEN` (see `t06b/known-limitations.json`).  The
semantic comparator (layer E) and reported-speech fidelity (R01–R04) are
reference rule sets that are not yet wired into a pipeline.

## Deep analysis

`sibling branch arena/9691f0c2` contains `docs/analysis/mmdp-deep-analysis.md` —
a deep search & analysis of the deliberation thread (28 block files, 364 KB) with
three evidence classes: machine census, re-execution, and prior-art scan. A copy
of that report lives here at `docs/analysis/mmdp-deep-analysis.md` with an
evidence index at `docs/analysis/evidence/`.

Key findings relevant to this branch:

* **F9** — the repository previously contained zero implementation; the `t04/`
  and `t06b/` modules here are the first real code (seed for `src/mmdp/`).
* **F2/F3** — re-execution reproduces the exact recorded numbers:
  `NAIVE 4/8`, `REJECT-ALL 5/8`, `FAIR 8/8` (T04) and `FIXED 16/16`,
  `their-type 14/16`, `invisible [B07, B09]` (T06b).
* **F4/F5/F6** — both JSON Schemas pass `Draft202012Validator.check_schema`
  under jsonschema 4.26.0; `fastjsonschema` compiles them silently; forbidden
  fields (`completion_status`, `confidence`, …) are rejected by a live validator.

**Prior-art positioning:** MMDP's value is disagreement-mapping + adjudication,
not vote aggregation. Multiagent-debate gains largely collapse against
matched-compute majority voting (Du et al. 2023 and follow-through), which
vindicates the thread's thesis that agreement is not evidence. MMDP's T06b is
stricter than current span-grounded extraction practice in pinned NFC source
identity, a named UTF-16 offset convention with non-BMP negative tests, an
explicit Cf-policy, degenerate-span rejection, and the `¬P ≠ ¬Proven(P)`
qualifier distinction (`epistemic_operator`, `relation_kind`).

## Running all tests

```
python3 -m unittest discover -s tests
```
