"""T04 conformance tests (stdlib unittest — no external deps).

Asserts the discriminating behaviour verified in the reference analysis:

    * FAIR passes all 8 checks (C1..C8).
    * NAIVE fails C3, C4, C5, C6 (front-run squat + budget refutes the flood).
    * REJECT-ALL admits nothing (5/8: vacuity control).
    * Fair queue prevents starvation (T04b starvation scenario).
"""

import unittest

from t04.kernel import FAIR, FIFO, Kernel, NAIVE, reject_all
from t04.suite import scenario, suite


class T04Conformance(unittest.TestCase):
    def counts(self, label, cfg, cls=Kernel):
        k, root, v = scenario(cfg, cls)
        results = suite(cfg, cls)
        return k, root, v, results

    def test_fair_passes_all_eight(self):
        results = suite(FAIR)
        passed = [n for n, ok, _ in results if ok]
        self.assertEqual(
            [n for n, _, _ in results],
            passed,
            f"FAIR must pass C1..C8; failures: {[n for n, ok, _ in results if not ok]}",
        )

    def test_naive_fails_exactly_c3_c4_c5_c6(self):
        results = suite(NAIVE)
        failures = [n for n, ok, _ in results if not ok]
        self.assertEqual(
            failures,
            ["C3 valid objection survives", "C4 valid objection blocks root",
             "C5 flood does not block", "C6 budget never refutes"],
            msg=f"NAIVE must fail exactly C3,C4,C5,C6; got {failures}",
        )

    def test_naive_score_is_four(self):
        results = suite(NAIVE)
        self.assertEqual(sum(1 for _, ok, _ in results if ok), 4)

    def test_fair_score_is_eight(self):
        results = suite(FAIR)
        self.assertEqual(sum(1 for _, ok, _ in results if ok), 8)

    def test_reject_all_is_vacuity_control(self):
        # Admits nothing: C3/C4/C5 fail, everything else passes -> 5/8.
        results = suite(reject_all(dict(FAIR)))
        failures = [n for n, ok, _ in results if not ok]
        self.assertEqual(
            failures,
            ["C3 valid objection survives", "C4 valid objection blocks root",
             "C5 flood does not block"],
            msg=f"REJECT-ALL must fail exactly C3,C4,C5; got {failures}",
        )
        self.assertEqual(sum(1 for _, ok, _ in results if ok), 5)

    def test_fair_queue_prevents_starvation(self):
        """T04b: well-formed flood, honest objection arrives LAST.

        FAIR round-robin sustains it; FIFO lets the flood starve it.
        """
        from t04.kernel import cid

        def starvation(cfg, cls=Kernel):
            k = cls(cfg)
            subs = [k.add_claim(f"p{i}") for i in range(1, 407)]
            root = k.add_claim("root", deps=subs[:6])
            p1 = subs[0]
            for t in subs[6:]:  # 400 admissible objections ahead of honest
                k.submit("adv", t, "method_defect", "source_review")
            v = cid("obj", p1, "hidden_premise", "premise_disclosure")
            k.submit("honest", p1, "hidden_premise", "premise_disclosure")
            k.examine(
                budget=20,
                oracle=lambda o: "sustained" if o.target == p1 else "unresolvable",
            )
            return k, root, v

        k_fair, root_f, v_f = starvation(FAIR)
        k_fifo, root_i, v_i = starvation(FIFO)

        self.assertEqual(k_fair.objs[v_f].lifecycle, "sustained")
        self.assertIn(v_f, k_fair.blocked_by(root_f))
        self.assertFalse(k_fair.accepted(root_f))

        self.assertEqual(k_fifo.objs[v_i].lifecycle, "unresolvable")
        self.assertNotIn(v_i, k_fifo.blocked_by(root_i))
        self.assertTrue(k_fifo.accepted(root_i))


if __name__ == "__main__":
    unittest.main()
