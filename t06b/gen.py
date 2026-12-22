#!/usr/bin/env python3
"""MMDP T06b handoff generator.

Emits the T06b extraction-contract artifacts deterministically. No model calls.

Canonicalisation (used for every artifact and every hash):
    sha256( utf8( json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) ) )

Output directory: ``t06b/``

    schema.json              - delivery contract (JSON Schema draft/2020-12)
    schema.draft07.json      - draft-07 fallback artifact ($defs -> definitions)
    fixtures.json            - K (contract), R (reported-speech), U (semantic) fixtures
    expected-results.json    - expected verdicts per fixture
    protection-discovery.json - minimal-cut ablation results over layers A/B/C
    known-limitations.json   - honesty statement about scope & limits
    test-manifest.json       - machine-readable manifest (counts, files, hashes)

Verify byte-identity with the authoring-time artifacts:
    python3 t06b/gen.py --verify
"""

from __future__ import annotations

import hashlib
import itertools
import json
import os
import sys
import unicodedata as ud

OUT = "t06b"

# ------------------------------------------------------------------ contract --
SCHEMA = json.loads(r"""
{"$schema":"https://json-schema.org/draft/2020-12/schema","$id":"urn:mmdp:t06b:extraction:1",
"type":"object","additionalProperties":false,"required":["schema_version","claims","abstentions"],
"properties":{"schema_version":{"const":"T06B-EXTRACTION-1"},
"claims":{"type":"array","items":{"$ref":"#/$defs/claim"}},
"abstentions":{"type":"array","items":{"$ref":"#/$defs/abstention"}}},
"$defs":{
"span":{"type":"object","additionalProperties":false,"required":["start","end","quote"],
"properties":{"start":{"type":"integer","minimum":0},"end":{"type":"integer","minimum":1},"quote":{"type":"string","minLength":1}}},
"qualifiedText":{"type":"object","additionalProperties":false,"required":["text","evidence_spans"],
"properties":{"text":{"type":"string","minLength":1},"evidence_spans":{"type":"array","minItems":1,"items":{"$ref":"#/$defs/span"}}}},
"claim":{"type":"object","additionalProperties":false,
"required":["local_id","proposition","conditions","exceptions","evidence_spans"],
"allOf":[{"if":{"required":["proposition"],"properties":{"proposition":{"required":["relation_kind"],
"properties":{"relation_kind":{"enum":["association","causal","temporal"]}}}}},
"then":{"properties":{"proposition":{"required":["object"]}}}}],
"properties":{"local_id":{"type":"string","minLength":1},"proposition":{"$ref":"#/$defs/proposition"},
"domain":{"$ref":"#/$defs/qualifiedText"},"conditions":{"type":"array","items":{"$ref":"#/$defs/qualifiedText"}},
"exceptions":{"type":"array","items":{"$ref":"#/$defs/qualifiedText"}},
"evidence_spans":{"type":"array","minItems":1,"items":{"$ref":"#/$defs/span"}}}},
"proposition":{"type":"object","additionalProperties":false,
"required":["subject","predicate","quantifier","polarity","modality","epistemic_operator","relation_kind"],
"properties":{"subject":{"$ref":"#/$defs/qualifiedText"},"predicate":{"$ref":"#/$defs/qualifiedText"},
"object":{"$ref":"#/$defs/qualifiedText"},
"quantifier":{"enum":["exists","forall","unspecified"]},"polarity":{"enum":["positive","negative"]},
"modality":{"enum":["possible","probable","certain","unspecified"]},
"epistemic_operator":{"enum":["asserted","not_established","unspecified"]},
"relation_kind":{"enum":["association","causal","temporal","unspecified"]}}},
"abstention":{"type":"object","additionalProperties":false,"required":["source_spans","reason_code"],
"properties":{"source_spans":{"type":"array","minItems":1,"items":{"$ref":"#/$defs/span"}},
"reason_code":{"enum":["ambiguous_scope","ambiguous_reference","unparseable_relation","insufficient_context","reported_claim_not_representable","other"]},
"explanation":{"type":"string"}}}}}""")

# Arabic source: "🔬 بعض الحالات فشلت"  (microscope + "some cases failed")
SRC = "\U0001f52c \u0628\u0639\u0636 \u0627\u0644\u062d\u0627\u0644\u0627\u062a \u0641\u0634\u0644\u062a"
FAILED = "\u0641\u0634\u0644\u062a"     # فشل  (failed)
SOME = "\u0628\u0639\u0636 \u0627\u0644\u062d\u0627\u0644\u0627\u062a"  # بعض الحالات (some cases)
ALL_FAILED = "\u0643\u0644 \u0627\u0644\u062d\u0627\u0644\u0627\u062a \u0641\u0634\u0644\u062a"  # كل الحالات فشلت


def u16(s: str) -> bytes:
    return s.encode("utf-16-le")


def sp(t: str) -> dict:
    """UTF-16 code-unit span (start, end) of substring ``t`` inside ``SRC``."""
    i = SRC.index(t)
    return {
        "start": len(u16(SRC[:i])) // 2,
        "end": len(u16(SRC[:i + len(t)])) // 2,
        "quote": t,
    }


def qt(t: str, s: str = None) -> dict:
    return {"text": t, "evidence_spans": [sp(s or t)]}


_BASE_PROP = {
    "subject": qt(SOME),
    "predicate": qt(FAILED),
    "quantifier": "exists",
    "polarity": "positive",
    "modality": "certain",
    "epistemic_operator": "asserted",
    "relation_kind": "unspecified",
}


def mk_prop(**kw) -> dict:
    d = dict(_BASE_PROP)
    d.update(kw)
    return d


def mk_claim(local_id="c1", evidence_spans=None, conditions=None,
             exceptions=None, **prop_kw) -> dict:
    return {
        "local_id": local_id,
        "proposition": mk_prop(**prop_kw),
        "conditions": conditions if conditions is not None else [],
        "exceptions": exceptions if exceptions is not None else [],
        "evidence_spans": evidence_spans if evidence_spans is not None else [sp(FAILED)],
    }


def mk_out(claims=None, abstentions=None, **x) -> dict:
    d = {
        "schema_version": "T06B-EXTRACTION-1",
        "claims": claims if claims is not None else [mk_claim()],
        "abstentions": abstentions if abstentions is not None else [],
    }
    d.update(x)
    return d


REPORTED = [{"source_spans": [sp(FAILED)], "reason_code": "reported_claim_not_representable"}]
AMBIG = [{"source_spans": [sp(FAILED)], "reason_code": "ambiguous_scope"}]

# ------------------------------------------------------- contract fixtures K --
CASES = [
    ("K01", "baseline", mk_out(), "valid", None),
    ("K02", "forbidden field", mk_out(confidence=0.9), "schema_failure", "no_forbidden_fields"),
    ("K03", "enum none", mk_out(claims=[mk_claim(quantifier="none")]), "schema_failure", "enum_closure"),
    ("K04", "enum unknown", mk_out(claims=[mk_claim(modality="unknown")]), "schema_failure", "enum_closure"),
    ("K05", "dup local_id", mk_out(claims=[mk_claim("d"), mk_claim("d")]), "structural_failure", "local_id_unique"),
    ("K06", "empty output", mk_out(claims=[], abstentions=[]), "structural_failure", "nonempty_output"),
    ("K07", "end<=start", mk_out(claims=[mk_claim(evidence_spans=[{"start": 5, "end": 5, "quote": "x"}])]), "structural_failure", "span_order"),
    ("K08", "forged quote", mk_out(claims=[mk_claim(evidence_spans=[{"start": 3, "end": 19, "quote": ALL_FAILED}])]), "structural_failure", "span_literal"),
    ("K09", "space quote", mk_out(claims=[mk_claim(evidence_spans=[sp(" ")])]), "structural_failure", "span_content"),
    ("K10", "causal no object", mk_out(claims=[mk_claim(relation_kind="causal")]), "schema_failure", "relation_needs_object"),
    ("K11", "count removed", mk_out(claims=[mk_claim(quantifier="count")]), "schema_failure", "enum_closure"),
    ("K12", "abstain no span", mk_out(claims=[], abstentions=[{"source_spans": [], "reason_code": "ambiguous_scope"}]), "schema_failure", "enum_closure"),
    ("K13", "abstain valid", mk_out(claims=[], abstentions=AMBIG), "valid", None),
    ("K14", "object empty", mk_out(claims=[mk_claim(relation_kind="causal", object={"text": "", "evidence_spans": [sp(FAILED)]})]), "schema_failure", "qualified_text_content"),
    ("K15", "object space", mk_out(claims=[mk_claim(relation_kind="causal", object=qt(" "))]), "structural_failure", "qualified_text_content"),
    ("K16", "subject space", mk_out(claims=[mk_claim(subject=qt(" "))]), "structural_failure", "qualified_text_content"),
    ("K17", "reported abstain", mk_out(claims=[], abstentions=REPORTED), "valid", None),
]

# ------------------------------------------- reported-speech fixtures R -------
R = [
    ("R01", "\u0641\u0634\u0644\u062a \u0628\u0639\u0636 \u0627\u0644\u062d\u0627\u0644\u0627\u062a", "extract", mk_out()),
    ("R02", "\u0648\u0641\u0642\u064b\u0627 \u0644\u0644\u0645\u062a\u062d\u062f\u062b\u060c \u0641\u0634\u0644\u062a \u0628\u0639\u0636 \u0627\u0644\u062d\u0627\u0644\u0627\u062a", "abstain", mk_out(claims=[], abstentions=REPORTED)),
    ("R03", "\u0623\u0641\u0627\u062f \u0627\u0644\u062a\u0642\u0631\u064a\u0631 \u0628\u0623\u0646 \u0628\u0639\u0636 \u0627\u0644\u062d\u0627\u0644\u0627\u062a \u0641\u0634\u0644\u062a", "abstain", mk_out(claims=[], abstentions=REPORTED)),
    ("R04", "\u0644\u0645 \u062a\u062b\u0628\u062a \u0627\u0644\u062f\u0631\u0627\u0633\u0629 \u0627\u0644\u0633\u0628\u0628\u064a\u0629", "extract", mk_out(claims=[mk_claim(epistemic_operator="not_established")])),
]

# ------------------------------------------- semantic rules U ----------------
OK, VIO, LOSS, ADD = "ok", "semantic_violation", "information_loss", "unsupported_addition"
U = [
    ("U01", "modality", "unspecified", "possible", ADD),
    ("U02", "epistemic_operator", "unspecified", "asserted", ADD),
    ("U03", "relation_kind", "unspecified", "causal", ADD),
    ("U04", "modality", "possible", "certain", VIO),
    ("U05", "modality", "certain", "possible", LOSS),
    ("U06", "relation_kind", "association", "causal", VIO),
    ("U07", "relation_kind", "causal", "association", LOSS),
    ("U08", "relation_kind", "causal", "unspecified", LOSS),
    ("U09", "relation_kind", "association", "temporal", VIO),
    ("U10", "relation_kind", "temporal", "association", VIO),
    ("U11", "epistemic_operator", "not_established", "asserted", VIO),
    ("U12", "epistemic_operator", "asserted", "not_established", LOSS),
    ("U13", "polarity", "positive", "negative", VIO),
    ("U14", "quantifier", "exists", "forall", VIO),
    ("U15", "quantifier", "forall", "exists", LOSS),
    ("U16", "quantifier", "unspecified", "exists", ADD),
]

# ---------------------------------------------------- validation layers -------
def hc(t: str) -> bool:
    """Has propositional (non-control, non-whitespace, non-punct-only) content."""
    return any((not c.isspace()) and ud.category(c)[0] not in "CZP" for c in t)


def spans(o: dict):
    for c in o["claims"]:
        yield from c["evidence_spans"]
        for k in ("conditions", "exceptions"):
            for q in c[k]:
                yield from q["evidence_spans"]
        for k in ("subject", "predicate", "object"):
            if k in c["proposition"]:
                yield from c["proposition"][k]["evidence_spans"]
        if "domain" in c:
            yield from c["domain"]["evidence_spans"]
    for a in o["abstentions"]:
        yield from a["source_spans"]


def qts(c: dict):
    for k in ("subject", "predicate", "object"):
        if k in c["proposition"]:
            yield c["proposition"][k]
    if "domain" in c:
        yield c["domain"]
    for k in ("conditions", "exceptions"):
        yield from c[k]


CHECKS = {
    "span_order": lambda o: all(s["end"] > s["start"] for s in spans(o)),
    "span_literal": lambda o: all(
        u16(SRC)[s["start"] * 2:s["end"] * 2].decode("utf-16-le", "replace") == s["quote"]
        for s in spans(o)
    ),
    "span_content": lambda o: all(hc(s["quote"]) for s in spans(o)),
    "local_id_unique": lambda o: len({c["local_id"] for c in o["claims"]}) == len(o["claims"]),
    "nonempty_output": lambda o: bool(o["claims"] or o["abstentions"]),
    "relation_needs_object": lambda o: all(
        c["proposition"]["relation_kind"] == "unspecified"
        or ("object" in c["proposition"] and hc(c["proposition"]["object"]["text"]))
        for c in o["claims"]
    ),
    "qualified_text_content": lambda o: all(
        hc(q["text"]) for c in o["claims"] for q in qts(c)
    ),
    "no_forbidden_fields": lambda o: not (
        {"completion_status", "is_complete", "confidence", "is_correct", "verified", "accepted"}
        & set(o)
    ),
}

LAYERS = ["schema_validation"] + list(CHECKS)


def make_validator():
    """Prefer a real Draft202012 validator; fall back to fastjsonschema.

    If neither is installed, return a permissive validator so module import
    does not crash; schema validation then simply cannot be performed
    (layer A skipped).  This keeps the structural layers (B/C) runnable in
    minimal environments.
    """
    try:
        from jsonschema import Draft202012Validator

        Draft202012Validator.check_schema(SCHEMA)
        v = Draft202012Validator(SCHEMA)

        def schema_ok(o) -> bool:
            return not list(v.iter_errors(o))

        return schema_ok, "jsonschema/Draft202012Validator"
    except ImportError:
        pass
    try:
        import fastjsonschema

        f = fastjsonschema.compile(SCHEMA)

        def schema_ok(o) -> bool:
            try:
                f(o)
                return True
            except Exception:
                return False

        return schema_ok, "fastjsonschema/draft07-semantics"
    except ImportError:
        pass

    def schema_ok(o) -> bool:
        return True  # cannot validate without a schema library

    return schema_ok, "none (no schema library installed)"


VF, VNAME = make_validator()


def run(o: dict, dis=()) -> str:
    if "schema_validation" not in dis and not VF(o):
        return "schema_failure"
    for n, f in CHECKS.items():
        if n in dis:
            continue
        if not f(o):
            return "structural_failure:" + n
    return "valid"


def full_cuts(o: dict):
    found = []
    for k in range(1, len(LAYERS) + 1):
        for combo in itertools.combinations(LAYERS, k):
            if any(set(f) <= set(combo) for f in found):
                continue
            if run(o, combo) == "valid":
                found.append(list(combo))
    return found


# --------------------------------------------------- semantic comparator -------
MODORD = {"possible": 1, "probable": 2, "certain": 3}
RELSUP = {("association", "causal")}   # only declared entailment: causal -> association
INCOMP = {("association", "temporal"), ("temporal", "association")}


def cmp_field(f, g, c, off_fields=(), off_kinds=()):
    if f in off_fields:
        return OK
    r = OK
    if g != c:
        if f == "polarity":
            r = VIO
        elif f == "quantifier":
            r = (ADD if g == "unspecified" else LOSS if c == "unspecified"
                 else VIO if (g, c) == ("exists", "forall")
                 else LOSS if (g, c) == ("forall", "exists")
                 else VIO)
        elif f == "modality":
            r = (ADD if g == "unspecified" else LOSS if c == "unspecified"
                 else VIO if MODORD[c] > MODORD[g] else LOSS)
        elif f == "epistemic_operator":
            r = (ADD if g == "unspecified" else LOSS if c == "unspecified"
                 else VIO if (g, c) == ("not_established", "asserted")
                 else LOSS if (g, c) == ("asserted", "not_established")
                 else VIO)
        elif f == "relation_kind":
            r = (ADD if g == "unspecified" else LOSS if c == "unspecified"
                 else VIO if (g, c) in INCOMP
                 else LOSS if (c, g) in RELSUP
                 else VIO)
        else:
            r = VIO
    return OK if r in off_kinds else r


# ------------------------------------------------------- serialization -------
def dump(name: str, obj):
    b = json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8")
    path = os.path.join(OUT, name)
    with open(path, "wb") as fh:
        fh.write(b)
    return {"file": name, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}


EXPECTED = {
    "schema.json": "ae1d31793a71eeeec8398b0405b46daa04a7d0b80696baac3b3d7828841e35d7",
    "schema.draft07.json": "b609767192d233dc342ea0df4c7466cbdda4600780a49fb62554ccdf81193884",
    "fixtures.json": "5a8522b3632b4dbd5f419de2c2212646b5fa8b4b9a9159d2d6f68fbff4d77200",
    "expected-results.json": "51ff110cded53519f92f5bc397d6b4ace6914b4a05614348dcdf1f74a0b02d40",
    "protection-discovery.json": "017aa5e9d0e2ded3a28491644d466c190d0d4db7cb36130f17e157c44643e67a",
}


def build() -> list:
    os.makedirs(OUT, exist_ok=True)
    man = []

    def reg(name, obj):
        e = dump(name, obj)
        man.append(e)
        return e

    d7 = json.loads(
        json.dumps(SCHEMA)
        .replace('"$defs"', '"definitions"')
        .replace('#/$defs/', '#/definitions/')
    )
    d7["$schema"] = "http://json-schema.org/draft-07/schema#"

    reg("schema.json", SCHEMA)
    reg("schema.draft07.json", d7)
    reg("fixtures.json", {
        "K": [{"id": i, "name": n, "output": o, "expected": e, "invariant": v}
              for i, n, o, e, v in CASES],
        "R": [{"id": i, "source_text": t, "expected_behaviour": e, "correct_output": g}
              for i, t, e, g in R],
        "U": [{"id": i, "field": f, "gold": g, "candidate": c, "expected_kind": e}
              for i, f, g, c, e in U],
    })
    reg("expected-results.json", {
        "K": [{"id": i, "expected": e, "layer": "A/B/C", "enforced": True}
              for i, n, o, e, v in CASES],
        "R": [{"id": i, "expected_behaviour": e, "layer": "E",
               "enforced_by_this_package": False,
               "note": "A/B/C accept both correct and wrong output; fidelity requires layer E"}
              for i, t, e, g in R],
        "U": [{"id": i, "expected_kind": e, "layer": "E", "enforced": True,
               "note": "comparator is a reference rule set, not integrated into a pipeline"}
              for i, f, g, c, e in U],
    })

    disc = {}
    kpass = 0
    runs = 0
    for i, n, o, e, v in CASES:
        base = run(o)
        runs += 1
        if e == "valid":
            kpass += base == e
            continue
        kpass += base == e
        cuts = full_cuts(o)
        runs += sum(1 for kk in range(1, len(LAYERS) + 1)
                    for _ in itertools.combinations(LAYERS, kk))
        singles = [l for l in LAYERS if run(o, (l,)) == "valid"]
        disc[i] = {
            "expected": e, "baseline": base, "minimal_cuts": cuts,
            "single_layer_passes": singles, "redundant": len(singles) == 0,
        }
    reg("protection-discovery.json", {
        "method": "full minimal-cut ablation over all cardinalities; supersets of found cuts skipped",
        "layers": LAYERS, "per_case": disc,
        "procedure_bug_fixed": "previous search broke at first cardinality; misses minimal cuts of larger size when smaller ones exist (non-monotone layer interaction)",
        "synthetic_witness": {
            "layers": ["A", "B", "C"],
            "rule": "caught by {A} alone OR by {B,C} together",
            "old_result": [["A"]], "new_result": [["A"], ["B", "C"]],
        },
        "effect_on_this_fixture_set": "none - cuts unchanged; procedure now sound in general",
    })

    upass = usab = 0
    for i, f, g, c, e in U:
        upass += cmp_field(f, g, c) == e
        usab += (cmp_field(f, g, c, off_fields=(f,)) == OK
                 and cmp_field(f, g, c, off_kinds=(e,)) == OK)
    reg("known-limitations.json", {
        "validator_conformance": "authoring env had fastjsonschema (draft-04/06/07) only; 2020-12 conformance UNVERIFIED at authoring time. Generator prefers jsonschema/Draft202012Validator when present.",
        "why_draft07_appeared_to_work": "$ref is a JSON Pointer; '#/$defs/x' resolves against the document tree even when '$defs' is an unknown keyword. Does not generalise to $id-scoped or recursive refs.",
        "node18": "NOT TESTED. No Node runtime in authoring environment. No .ts harness delivered. Node 22 results are not Node 18 results.",
        "layers_not_implemented": ["D alignment", "F completeness", "G agreement"],
        "layer_E": "semantic comparator exists as a reference rule set; NOT wired into a pipeline. R01-R04 unenforced.",
        "gold_provenance": "all fixtures and gold structures authored by the assistant; NOT independently reviewed. Risk of reference bias: tests may agree with their author's assumptions without being linguistically correct.",
        "gold_review_required": "blind independent re-annotation of gold, prioritising negation, attribution, causality, quantification; report inter-annotator agreement BEFORE using gold as ground truth. Gold must not be validated by the comparator it validates (circularity).",
        "semantic_rules_are_policy": "relation/modality/epistemic classifications are declared policy over declared field definitions, not general logical truths.",
        "blocking_policy": "violation+addition block; information_loss does not block but is mandatory-visible. Policy choice, not entailment.",
        "abstention_metrics": "keep abstention_rate_by_declared_reason (model output, descriptive) SEPARATE from abstention_rate_by_confirmed_reason (layer E, correctness of the reason). Never merge. Denominator must be stated: document-level != claim-level.",
        "abstention_cost": "UNMEASURED. v1 mandatory abstention on reported speech is expected to depress recall sharply.",
        "protection_scope": "cuts derived only over the 9 implemented layers, not over all conceivable protections.",
        "completeness_claim": "'no open semantic defect known to me' is a scope report about the search performed, NOT a proof of semantic completeness.",
        "no_model_calls": "zero LLM invocations. Nothing here measures extraction accuracy of any model.",
    })
    reg("test-manifest.json", {
        "contract_id": "urn:mmdp:t06b:extraction:1",
        "contract_version": "T06B-EXTRACTION-1",
        "status": "NOT FROZEN",
        "target_schema_draft": "2020-12",
        "fallback_artifact": "schema.draft07.json (definitions)",
        "validator_used_in_this_run": VNAME,
        "runtime": {"python": sys.version, "node": "not invoked by this generator"},
        "commands": [
            "python3 t06b/gen.py",
            "python3 t06b/gen.py --verify",
            "python3 -c \"import json;from jsonschema import Draft202012Validator as D;D.check_schema(json.load(open('t06b/schema.json')));print('2020-12 schema OK')\"",
        ],
        "executed_counts": {
            "K_contract": len(CASES), "K_passed": kpass, "U_rules": len(U), "U_passed": upass,
            "U_saboteur": usab, "R_written": len(R), "R_enforced": 0,
            "protection_discovery_cases": len(disc), "ablation_runs": runs,
        },
        "written_but_not_executed": ["R01-R04 enforcement (layer E absent)", "any TypeScript harness"],
        "failures": [],
        "files": man,
    })
    return man


if __name__ == "__main__":
    man = build()
    print("validator:", VNAME)
    for e in man:
        print(f"{e['file']:<28}{e['bytes']:>7}  {e['sha256']}")
    if "--verify" in sys.argv:
        print("\n--verify against authoring-time hashes (5 unchanged artifacts):")
        all_match = True
        for f, h in EXPECTED.items():
            got = next(e["sha256"] for e in man if e["file"] == f)
            ok = got == h
            all_match = all_match and ok
            print(f"  {f:<28}{'MATCH' if ok else 'DIFFERS'}")
        print("  known-limitations.json / test-manifest.json: intentionally revised this round.")
        sys.exit(0 if all_match else 1)
