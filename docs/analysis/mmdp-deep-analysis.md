# MMDP Deliberation Thread — Deep Search & Analysis

[Permalink: MMDP Deliberation Thread — Deep Search & Analysis](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#mmdp-deliberation-thread--deep-search--analysis)

**Date:** 2026-12-22 · **Corpus:**`docs/deliberation-log/` — 28 verbatim block files + `index.md`, 364,283 bytes total · **Branch:**`arena/9691f0c2-multi-model-deliberation-platf`

**Method.** This is not a summary. Every claim below is grounded in one of three evidence classes:

1. **Machine census** — scripted greps over the whole corpus (defect IDs, metric anchors, fenced-code census, hash presence).
2. **Re-execution** — the three Python artifacts were extracted from their fenced blocks and actually run in this sandbox (Python 3.11.2, CPython — a _different_ interpreter from the thread's recorded 3.10.9); both JSON Schemas were validated with `jsonschema 4.26.0` (the exact version the thread's round-20 user environment claims) plus `fastjsonschema`.
3. **Prior-art scan** — targeted web search, cited inline.

Raw run logs, sources, and the patch derivative live in **`docs/analysis/evidence/`** (see §10).

* * *

## 1. Executive summary

[Permalink: 1. Executive summary](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#1-executive-summary)

| # | Finding | Evidence class |
|---|---|---|
| F1 | The defect chain **ع1–ع31 is fully continuous** across the corpus — every defect ID raised in one round is referenced or resolved in later rounds. No orphan defects. | census |
| F2 | Block 15's 158-line T06b file **re-executes cleanly (RC=0) on a different interpreter and reproduces every claimed number**: `16/16`, `their-type 14/16`, `invisible: [B07, B09]`, both isolations, the completion probe. This is the closest thing to `INDEPENDENTLY_REPRODUCED` that exists anywhere in the project — with an important scope caveat (§6.4). | re-execution |
| F3 | Block 09's "reproduction debt paid" T04 file **does not run as saved** — `NameError: name 'valid_oid' is not defined` (line 90, via `scenario()` line 75). One restored binding (`valid_oid = v`) makes it reproduce the thread's recorded numbers **exactly**: `NAIVE 4/8`, `REJECT-ALL 5/8`, `FAIR 8/8`. The claimed results are real; the as-saved artifact is not self-contained. | re-execution |
| F4 | Both embedded JSON Schemas (block 16 candidate, block 19 legal form) **pass `Draft202012Validator.check_schema` under jsonschema 4.26.0** — confirming round 20's reclassification: the 2020-12 declaration stands on its own; `schema.draft07.json` is a portability piece, not a contract requirement. | re-execution |
| F5 | `fastjsonschema` **compiles both 2020-12 schemas silently** — round 17's "silent-compliance risk" (K01/K08) is reproduced, not just narrated. | re-execution |
| F6 | The forbidden-field enforcement is **real, not declarative**: instances carrying `completion_status` or `confidence` are rejected by a live validator; the empty-extraction instance validates. This re-executes the round-17 `not`-clause claims (K02/K03) from outside their authoring environment. | re-execution |
| F7 | **Anchor gaps between the session record and the saved corpus.** The record's key-results list carries three numbers that appear nowhere in the saved files: `K01–K17 17/17` (saved block 17 has `K01–K13 13/13`), a `U01–U16 16/16` gold-probe suite (absent as a suite), and `ablation_runs 7154` (absent; the word "ablation" appears nowhere, though block 07 does contain `fair_queue`). Blocks 12–27 must be treated as **reconstructions pending byte-comparison** against the original thread; block 07 may also be partial. | census |
| F8 | All **seven** delivery-record hashes from block 19 are present and intact; but only **3/7** artifact bodies are embedded, and the embedded `schema.json` body hashes to `4931d81f…`, not the recorded `ae1d3179…` — a discrepancy the block's own provenance note declares by construction. The hash table therefore remains **unverified**, exactly as block 19 §4 states. | census |
| F9 | The **repository contains zero implementation**. README is 36 bytes; everything in the thread — MMDP-01..07, T01–T07, the T06B package — is specification and evidence only. The single executable kernel artifact (block 09's T04 file, ~90 lines) is one line away from running. | census |
| F10 | The thread's central thesis is **better supported by the 2023–2026 literature than its own authoring rounds acknowledged**: multiagent-debate gains largely collapse against matched-compute majority voting, which vindicates the thread's insistence that agreement is not evidence (§8). | web |

* * *

## 2. Thread anatomy

[Permalink: 2. Thread anatomy](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#2-thread-anatomy)

The corpus is one English question (block 00) plus 27 responses in alternating voices (critical-reviewer / decision-maker), evolving through five phases:

| Phase | Blocks | Subject | Terminal state |
|---|---|---|---|
| I. Foundation | 01–03 | "You are not a courier"; MMDP proposal; protocol note (independent verification, disagreement-map thesis) | Platform framed as _evidence system_, not message relay |
| II. Core & T04 | 04–07 | MMDP-01..07 roadmap; review verdict ع1–ع6; T04 objection admissibility executed (ع7–ع9) | T04 REFERENCE-TESTED (author-reported) |
| III. Fairness & Sybil | 08–09 | T04c scheduling fairness spec; T04 file delivered (reproduction debt); Sybil ruled **OUT OF SCOPE** (ع10–ع14) | T04c REFERENCE-TESTED — author-reported |
| IV. Attribution & Extraction | 10–19 | T06 quantifier/polarity/conditions/exceptions (ع15–ع19); T06b extraction fidelity (ع20–ع26); contract freeze attempt (K01–K13); contract revision R1–R4; handoff package | `FREEZE NOT AUTHORIZED` |
| V. Governance closure | 20–27 | Environment correction; no-channel admission; decision record; `DECLARED/EXECUTED/INDEPENDENTLY_REPRODUCED`; runtime provenance; three principles; final status | `T06b.2 HANDOFF INCOMPLETE · FREEZE NOT AUTHORIZED` |

Voice alternation holds cleanly through Phase IV and loosens in Phase V, where both voices converge on the same governance register.

* * *

## 3. Decision ledger (surviving decisions, with their home block)

[Permalink: 3. Decision ledger (surviving decisions, with their home block)](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#3-decision-ledger-surviving-decisions-with-their-home-block)

| ID | Decision | Home | Status at closure |
|---|---|---|---|
| D1 | Multi-model deliberation is an **evidence system**; the human is an adjudicator, not a courier | 01, 03 | Standing thesis |
| D2 | Objections need an **admissibility lifecycle** (grounds × criteria), not a vote | 05, 07 | T04 executed; kernel code exists (09) |
| D3 | Sybil resistance **OUT OF SCOPE** (Douceur 2002); fairness tested by role-budget instead | 08, 09 | Standing |
| D4 | Attribution must preserve **quantifier, polarity, modality, conditions, exceptions**; prose is a _view_, not a source | 10, 11 | T06 12/12 (author-reported) |
| D5 | Extraction claims need `epistemic_operator` and `relation_kind` as first-class fields; `¬P ≠ ¬Proven(P)` | 13 | Standing |
| D6 | `completion_status` is **derived by the host**, never declared by the model | 13, 14 | Enforced by schema `not`-clauses (19; re-executed here) |
| D7 | Forbidden model-claimed fields (`is_complete`, `confidence`, `is_correct`, `verified`, `accepted`, `consensus`, `final_answer`) banned at schema level | 14, 16, 19 | Re-executed here (F6) |
| D8 | `relation_kind` compared by **transition table** (OK/STRENGTH/CROSS/COARSEN), never numeric ladders | 18 | Declared, unimplemented |
| D9 | Contract freeze **blocked** until: blind gold review → generator run with RUN-RECORD → independent hash derivation | 22–27 | Gate sequence standing |
| D10 | Vocabulary `DECLARED / EXECUTED / INDEPENDENTLY_REPRODUCED`; principles `POSITIVE_CONTROL`, `EXECUTION_PROVENANCE`, `REPRODUCTION_SCOPE`; plus "no attribution before observation" | 23–27 | Adopted |

* * *

## 4. Defect registry — continuity audit

[Permalink: 4. Defect registry — continuity audit](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#4-defect-registry--continuity-audit)

Census result: **ع1–ع31 all present, zero orphans.**

| Block | Defects raised | Subject | Later disposition |
|---|---|---|---|
| 03 | ع2, ع4 (first appearance) | repo/protocol corrections | resolved in-block |
| 05 | ع1–ع6 | MMDP-01 core verdict | ع-driven rewrites in 06 |
| 07 | ع7–ع9 | T04 execution defects | fixed in 09's file |
| 09 | ع10–ع14 | reproduction-round defects | LRU/verified-gate/idempotence fixes in-file |
| 11 | ع15–ع19 | T06 core defects | corrected core, render binding |
| 13 | ع20–ع26 | T06b.1/.2: UTF-16 convention, NFC pin, empty spans, Cf policy, `¬P` conflation, relation invisibility, declared completion | 14's contract; 15's rebuild |
| 17–18 | ع27–ع31 | environment-bound defects; classification revision → `CONTRACT REVISION REQUIRED` (R1–R4) | 19's package; 20's reclassification |
| 19 | (self-corrections) | mislabeled provenance line; unqualified saboteur number | disclosed in-block |
| 21–27 | (no new ع) | governance defects instead: channel, vocabulary, provenance | statuses/rules adopted |

Regex artifacts (`ع500`, `ع2020`) are false positives from Arabic words ending in ع adjacent to numerals — verified and dismissed.

K-numbering (K01–K13, environment-bound keys) lives in block 17 with cross-references in 19/20. The session record's `K01–K17` conflicts with the saved corpus's `K01–K13` — see F7/§6.2.

* * *

## 5. Re-execution audit — what actually runs

[Permalink: 5. Re-execution audit — what actually runs](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#5-re-execution-audit--what-actually-runs)

### 5.1 Block 15 — T06b file: **full pass**

[Permalink: 5.1 Block 15 — T06b file: full pass](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#51-block-15--t06b-file-full-pass)

```
interpreter: Python 3.11.2 (CPython)   exit_code=0
FIXED 16/16   their-type 14/16
invisible to their type: ['B07', 'B09']
  B08 pure FIXED: ('violation', [('epistemic_operator', 'critical')]) their: [] -> valid
  B07 pure FIXED: ('violation', [('relation_strength', 'critical')]) their: [] -> valid
  completion: model='complete', 1 of 2 gold -> completeness_failure
```

Every number matches block 15's claims and block 13's table (14/16 their-type; B07/B09 invisible). T06b.1 probes reproduce: UTF-16/codepoint offset divergence (`cp + u16 → False`, slicing `عض الحالات فشلت`), hidden U+200F Cf detection, NFC unification vs NFKC-only presentation forms, whitespace-only span rejection.

**Caveat (governance-honest):** this is a _different interpreter and environment_, but the _same author's code and self-authored gold_. Per `REPRODUCTION_SCOPE` it proves code behavior, not fidelity-to-source. The thread's vocabulary has no name for this state — §6.4 proposes one.

### 5.2 Block 09 — T04 kernel: **fails as saved; reproduces after a one-line restoration**

[Permalink: 5.2 Block 09 — T04 kernel: fails as saved; reproduces after a one-line restoration](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#52-block-09--t04-kernel-fails-as-saved-reproduces-after-a-one-line-restoration)

As-saved:

```
NameError: name 'valid_oid' is not defined   (line 90, via scenario() line 75)
```

Diagnosis: `submit()` derives `oid = cid("obj", t, g, cr)` deterministically, so the adversarial valid submission's oid equals the precomputed `v`; the binding `valid_oid = v` was lost (transcription or original). The evidence-directory derivative (`block09-py0-patched.py`) restores that one binding — verbatim block file untouched — and runs:

```
NAIVE 4/8       ['C3 valid survives', 'C4 valid blocks root', 'C5 flood does not block', 'C6 budget never refutes']
REJECT-ALL 5/8  ['C3 valid survives', 'C4 valid blocks root', 'C5 flood does not block']
FAIR 8/8        []
```

**Exactly the thread's recorded numbers.** Conclusions: (a) the recorded T04 results are genuine; (b) the as-saved artifact fails its own "reproduction debt paid" purpose and must be logged `DEFICIENT` under `EXECUTION_PROVENANCE` until re-delivered whole.

Block 07's python fence is a 7-line _fragment_ (undefined `k`, `subs`, `valid_oid`) — an excerpt, not a standalone program; noted as a fragment, not a failure, but it references the same missing binding, supporting the transcription-loss hypothesis.

### 5.3 Schemas — metaschema, silent-compliance, and forbidden-field probes

[Permalink: 5.3 Schemas — metaschema, silent-compliance, and forbidden-field probes](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#53-schemas--metaschema-silent-compliance-and-forbidden-field-probes)

Ran against both embedded schemas (block 16 candidate; block 19 legal form with the eight `allOf/not/required` clauses):

| Probe | block 16 | block 19 |
|---|---|---|
| `Draft202012Validator.check_schema` (jsonschema **4.26.0**) | OK | OK |
| `fastjsonschema.compile` (silent 2020-12 acceptance) | compiles | compiles |
| empty extraction `{claims:[], abstentions:[]}` | valid | valid |
| + `completion_status` | **invalid** ✓ | **invalid** ✓ |
| + `confidence` | **invalid** ✓ | **invalid** ✓ |

This (a) confirms round 20's environment correction — the 2020-12 declaration validates natively at exactly the claimed user version, making the draft-07 downgrade an environment adaptation, not a contract requirement; (b) reproduces round 17's K01/K08 silent-compliance finding; (c) upgrades K02/K03 from author-reported to **externally re-executed**.

### 5.4 Not executed

[Permalink: 5.4 Not executed](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#54-not-executed)

36 TypeScript fences (blocks 01, 03–06, 08, 10–14, 16 — includes `scheduleRound`, `ExaminationTicket`, the T06 core, `T06B-EXTRACTION-1`), 1 Rust sketch, 3 TLA+ gates, 3 bash blocks. No TS/tla toolchain was run; all remain **DECLARED-only**. This is the largest unverified surface in the corpus.

* * *

## 6. Numeric cross-audit

[Permalink: 6. Numeric cross-audit](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#6-numeric-cross-audit)

### 6.1 Metrics present and consistent

[Permalink: 6.1 Metrics present and consistent](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#61-metrics-present-and-consistent)

| Metric | Files | Cross-check |
|---|---|---|
| T04: NAIVE 4/8 · REJECT-ALL 5/8 · FAIR 8/8 | 07, 09 | **re-executed, exact match** (after 1-line patch) |
| T06: 4/12 → 12/12 | 11 | declared (TS, not run) |
| T06b detector: 16/16 · their-type 14/16 | 13, 15 (+ 18, 19, 21, 23, 24, 26, 27) | **re-executed, exact match** |
| K-suite 13/13 | 17, 18, 19, 21, 23, 24, 27 | partially re-executed (metaschema + forbidden fields); full suite not re-run |
| Saboteur 11/11 → 16/16 | 17 → 19 | supersession chain documented in-corpus ✓ |
| R_written=4 · R_enforced=0 | 17, 19, 20, 21, 23, 27 | chain consistent; full-search claim not re-derived here |
| 7 delivery-record hashes | 19 | all present ✓; bodies 3/7; embedded-body ≠ recorded hash by disclosed construction |
| protection_matrix rows = 14 | 19 (embedded manifest) | counted: **14** ✓ |
| Node 22.16.0 / Py 3.13.5 / jsonschema 4.26.0 | 17, 20, 21, 25 | internally consistent; 4.26.0 independently confirmed here |
| Py 3.10.9 / CPython / UCD gap | 18, 19, 21, 25, 26 | the `unidata_version` retro-deficiency is logged, not erased ✓ |

### 6.2 Anchor gaps (session record ↔ corpus) — F7

[Permalink: 6.2 Anchor gaps (session record ↔ corpus) — F7](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#62-anchor-gaps-session-record--corpus--f7)

| Record anchor | In saved corpus | Verdict |
|---|---|---|
| `K01–K17 17/17` | only `K01–K13 13/13` (17, 19) | **divergent** |
| `U01–U16 16/16` gold probes | absent as a suite | **missing** |
| `ablation_runs 7154` | absent (word "ablation" appears nowhere) | **missing** |
| "fair_queue ablation" in block 07's record | `fair_queue` present in 07 (1 hit); ablation table absent | **possibly partial block 07** |
| `protection cases 14` | protection_matrix = 14 rows in 19 | **satisfied** ✓ |

**Consequence:** blocks 12–27 (and possibly parts of 07) are high-fidelity reconstructions from the session record, not certified verbatim transcripts. Recommendation A1 (§9) closes this.

### 6.3 Hash verification state

[Permalink: 6.3 Hash verification state](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#63-hash-verification-state)

Only the three embedded bodies (schema.json 5,043 B canonical; known-limitations 2,068 B; test-manifest 3,451 B) are byte-verified canonical JSON. The 7 recorded hashes describe a delivery whose files never crossed a channel (round 21) — they remain **verified-by-nothing** until re-delivery or generator re-derivation. Block 19 §4 says precisely this; the audit confirms it.

### 6.4 Vocabulary gap this audit exposes

[Permalink: 6.4 Vocabulary gap this audit exposes](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#64-vocabulary-gap-this-audit-exposes)

The governance vocabulary (`DECLARED / EXECUTED / INDEPENDENTLY_REPRODUCED`) cannot express what §5 did: a **different environment re-executed the same author's artifact and reproduced the numbers**. That is more than `EXECUTED` (single env) and far less than `INDEPENDENTLY_REPRODUCED` (requires a received original + second author/env + hash derivation). Proposed addition, consistent with the corpus's own rule ("translate out-of-vocabulary states and annotate, never invent a fourth value silently" — block 24 §4, which permits exactly this move _with annotation_):

```
REEXECUTED_EXTERNALLY : second environment, same-author artifact, outputs re-derived;
                        scope: code behavior only (REPRODUCTION_SCOPE)
```

Under this status: block 15's file → `REEXECUTED_EXTERNALLY`; block 09's → `DEFICIENT` as-saved, `REEXECUTED_EXTERNALLY` as patched derivative; both schemas → `REEXECUTED_EXTERNALLY` (metaschema + probes).

* * *

## 7. Repository-vs-thread gap

[Permalink: 7. Repository-vs-thread gap](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#7-repository-vs-thread-gap)

`git ls-files`: README.md (36 bytes: `# Multi-Model-Deliberation-Platform`) \\+ 30 documentation files. **No `src/`, no tests, no package, no CI.** Against the thread's own roadmap (MMDP-01..07 in block 04; T01–T07 in blocks 05–06; the seven-file T06B package in 19), the implementation debt is total. The thread itself would classify the entire platform as: Specification `DECLARED`, everything else — not started.

The one artifact closest to production is block 09's kernel (runs after §5.2's one-line fix, exhibits the documented NAIVE/REJECT-ALL/FAIR separation) — the natural seed for the first real `src/` module.

* * *

## 8. Prior-art scan (web, 2026-12-22)

[Permalink: 8. Prior-art scan (web, 2026-12-22)](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#8-prior-art-scan-web-2026-12-22)

**Multiagent debate.** Du et al. (2023) established the debate paradigm: multiple instances critique and revise answers over rounds, reported gains on GSM8K/MMLU [1](https://arxiv.org/pdf/2305.14325). But the follow-through literature found most of the gain is "ask more than once": majority voting at matched compute captured most of the improvement (GSM8K 81.0 vs 85.0), later evaluations found no MAD method exceeding 20% win-rate vs CoT across 36 configurations, and debate sometimes flipped correct answers to incorrect [2](https://www.alphaxiv.org/abs/2305.14325), [3](https://rigordesk.com/blog/what-research-says-multi-agent-deliberation). **This is the thread's thesis, empirically:** agreement/voting is not evidence (blocks 01, 03, 12), and MMDP's real differentiator is the machinery debate papers lack — admissible-objection lifecycle, examination fairness, attribution integrity, and a governance gate that refuses to freeze on self-report.

**Span-grounded extraction & schema-enforced output.** Current practice anchors citations to verbatim spans with resolvable IDs and block-on-unresolved markers [1](https://geodocs.dev/technical/how-to-build-answer-grounding-pipeline); claim-evidence decomposition under JSON-schema-constrained decoding with programmatic span mapping [2](https://arxiv.org/html/2602.21045v1); constrained decoding over a citation grammar requiring verbatim evidence snippets [3](https://arxiv.org/pdf/2606.07130). MMDP's T06b is **stricter than all three** in ways none of them handle: pinned NFC source identity, a _named_ offset convention (UTF-16) with non-BMP negative tests, an explicit Cf-policy with codepoint diagnostics, degenerate-span rejection, and semantic qualifier fields (`epistemic_operator`, `relation_kind`) that force the `¬P ≠ ¬Proven(P)` distinction. The prior art validates feasibility; it does not supersede the thread's contributions — it also shows the ecosystem has no standard for the qualifier semantics, which is where MMDP could lead.

* * *

## 9. Recommended next actions (ordered, concrete)

[Permalink: 9. Recommended next actions (ordered, concrete)](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#9-recommended-next-actions-ordered-concrete)

1. **Close F7:** re-paste the original thread (or at least blocks 07, 13, 15, 17, 19) and byte-compare against the saved files; either certify 12–27 verbatim or mark them `RECONSTRUCTED` in `index.md`.
2. **First real code:** land block 09's kernel as `src/mmdp/t04.py` (with the `valid_oid = v` binding restored and the fix documented) + pytest for the eight C1–C8 checks; the three configs' expected outputs are already known (4/8, 5/8, 8/8).
3. **Second module:**`src/mmdp/t06b/` — span validator (block 12's `validateSpan` semantics + block 15's hard variant), schema.json (block 19 body), the 16 Arabic fixtures; port K-suite + saboteur as pytest. Everything needed is already in-corpus and the schema is now machine-validated.
4. **Blind gold review** using the `REVIEW-RECORD` template (block 27 §0) — before any generator run, per the pinned gate order.
5. **Generator run with a full `T06B-RUN-RECORD-1`** (block 26 §2) — first `EXECUTED` entry with complete provenance; then independent hash derivation; then the freeze gate reopens.
6. **Governance amendment:** adopt `REEXECUTED_EXTERNALLY` (§6.4) via the corpus's own translate-and-annotate rule.
7. **Prior-art positioning** (§8) in README: cite Du et al. and the matched-compute critique as the _reason_ MMDP's value is disagreement-mapping + adjudication, not vote aggregation.

* * *

## 10. Evidence index (`docs/analysis/evidence/`)

[Permalink: 10. Evidence index (docs/analysis/evidence/)](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#10-evidence-index-docsanalysisevidence)

| File | Content |
|---|---|
| `block15-py0-source.py` / `block15-py0-run.txt` | block 15's file as extracted; raw re-execution log (RC=0) |
| `block09-py0-source.py` / `block09-py0-run.txt` | block 09's file as extracted; raw failure log (NameError) |
| `block09-py0-patched.py` / `block09-py0-patched-run.txt` | one-line derivative; raw log (4/8 · 5/8 · 8/8) |
| `block07-py0-source.py` / `block07-py0-run.txt` | block 07's fragment; raw failure log (fragment, expected) |
| `schema-validation.txt` | metaschema + fastjsonschema + forbidden-field probes, both schemas |

Regenerate the corpus census with: `python3 - <<... >>` style greps over `docs/deliberation-log/` (defect IDs: `ع[0-9]+`; anchors: the §6.1 metric list).

* * *

## 11. Contradictions & risks (consolidated)

[Permalink: 11. Contradictions & risks (consolidated)](https://github.com/Abdus2023/Multi-Model-Deliberation-Platform/blob/arena/9691f0c2-multi-model-deliberation-platf/docs/analysis/mmdp-deep-analysis.md#11-contradictions--risks-consolidated)

1. **Block 09 title vs behavior** — "دَين الاستنساخ — مُسدَّد" (reproduction debt paid), yet the artifact crashes as saved. Severity: medium (numbers genuine; artifact non-self-contained).
2. **Session record vs corpus** (F7) — three anchors unreconciled; provenance of 12–27 downgraded until compared.
3. **Hash table verified-by-nothing** (F8) — disclosed in-block, but it means the "package" is still a delivery _record_, not a delivery.
4. **TS/TLA surface entirely unexecuted** (§5.4) — the largest claimed-but-never-run mass in the project; the thread never claimed otherwise, but the audit makes the size explicit: 36 TS + 1 Rust + 3 TLA+ fences.
5. **Gold self-authorship** — every discriminator in B01–B16 tests against a gold the same author wrote; the blind review (action 4) remains the single highest-leverage unstarted item.
6. **ρ remains uncomputed** — correctly: the corpus itself flags every agreement number as decor until a real model call happens. No block violates this at closure.
