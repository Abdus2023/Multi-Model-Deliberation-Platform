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

## Running all tests

```
python3 -m unittest discover -s tests
```
