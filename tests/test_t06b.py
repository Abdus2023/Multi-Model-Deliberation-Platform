"""T06b extraction-contract tests.

Covers the K contract cases (schema + structural layers A/B/C), the U semantic
comparison rules, and per-control saboteur checks.  stdlib unittest only;
fastjsonschema/jsonschema used when present (it is in this environment).
"""

import json
import os
import unittest

from t06b.gen import (
    CASES, R, U, CHECKS, LAYERS, run, full_cuts, cmp_field, OK, VIO, LOSS, ADD,
    SCHEMA,
)


def base_verdict(verdict: str) -> str:
    """Strip the structural layer suffix: 'structural_failure:span_order' ->
    'structural_failure'."""
    return verdict.split(":")[0]


class T06bContract(unittest.TestCase):
    def test_k_contract_matches_expected(self):
        """All 17 K cases must yield their expected base verdict."""
        for i, n, o, e, inv in CASES:
            got = base_verdict(run(o))
            self.assertEqual(got, e, f"{i} ({n}): expected {e}, got {run(o)}")

    def test_k_case_layers(self):
        """Spot-check the structural layer reported for key cases."""
        self.assertEqual(run(CASES[4][2]), "structural_failure:local_id_unique")  # K05
        self.assertEqual(run(CASES[5][2]), "structural_failure:nonempty_output")   # K06
        self.assertEqual(run(CASES[6][2]), "structural_failure:span_order")        # K07
        self.assertEqual(run(CASES[7][2]), "structural_failure:span_literal")      # K08
        self.assertEqual(run(CASES[8][2]), "structural_failure:span_content")      # K09

    def test_saboteur_full_cut_makes_case_pass(self):
        """Disabling every layer in a case's minimal cut must make it pass."""
        for i, n, o, e, inv in CASES:
            if e == "valid":
                continue
            cuts = full_cuts(o)
            self.assertTrue(cuts, f"{i}: expected at least one minimal cut")
            for cut in cuts:
                self.assertEqual(run(o, cut), "valid",
                                 f"{i}: disabling full cut {cut} must make it pass")

    def test_saboteur_single_layer_sufficient_for_structural(self):
        """Where a structural case has a single-layer minimal cut, disabling it
        suffices.  (Some cases, e.g. K07, need two layers because the span fails
        more than one structural check.)"""
        for i, n, o, e, inv in CASES:
            if e != "structural_failure":
                continue
            cuts = full_cuts(o)
            single_cuts = [c for c in cuts if len(c) == 1]
            for cut in single_cuts:
                self.assertEqual(run(o, cut), "valid",
                                 f"{i}: disabling single layer {cut} must make it pass")

    def test_saboteur_unrelated_layer_does_not_help(self):
        """Disabling an unrelated single layer must NOT make a failing case pass."""
        for i, n, o, e, inv in CASES:
            if e == "valid":
                continue
            cuts = full_cuts(o)
            protected = set().union(*[set(c) for c in cuts])
            for layer in LAYERS:
                if layer in protected:
                    continue  # protecting layers are covered by the full-cut test
                got = run(o, (layer,))
                self.assertNotEqual(got, "valid",
                                    f"{i}: disabling unrelated {layer} must not make it pass")

    def test_u_rules(self):
        """All 16 U semantic rules must classify as expected."""
        ok = sum(1 for _, f, g, c, exp in U if cmp_field(f, g, c) == exp)
        self.assertEqual(ok, len(U), f"U rules: {ok}/{len(U)}")

    def test_u_saboteur(self):
        """Disabling the field or the kind must neutralise each U rule."""
        usab = 0
        for _, f, g, c, exp in U:
            if exp == OK:
                continue
            usab += (cmp_field(f, g, c, off_fields=(f,)) == OK
                     and cmp_field(f, g, c, off_kinds=(exp,)) == OK)
        non_ok = [u for u in U if u[4] != OK]
        self.assertEqual(usab, len(non_ok), f"U saboteur: {usab}/{len(non_ok)}")

    def test_artifacts_exist(self):
        for name in ("schema.json", "schema.draft07.json", "fixtures.json",
                     "expected-results.json", "protection-discovery.json",
                     "known-limitations.json", "test-manifest.json"):
            self.assertTrue(os.path.exists(os.path.join(os.path.dirname(__file__),
                                                        os.path.pardir, "t06b", name)),
                            f"missing artifact {name}")

    def test_artifact_hashes_deterministic(self):
        """Regenerating must be byte-deterministic (re-run gen.build)."""
        import t06b.gen as g
        first = [e["sha256"] for e in g.build()]
        second = [e["sha256"] for e in g.build()]
        self.assertEqual(first, second, "gen.py build must be byte-deterministic")


if __name__ == "__main__":
    unittest.main()
