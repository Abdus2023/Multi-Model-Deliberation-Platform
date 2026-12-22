"""T04 conformance suite: adversarial scenario + eight checks (C1..C8).

Scenario (front-run squat + vague flood + well-formed flood):

    * 206 claims p1..p206; ``root`` depends on p1..p6.
    * Adversary front-runs a valid objection on ``p1`` (the squat).
    * 200 vague, *inadmissible* objections (nonexistent target / malformed ground).
    * 200 well-formed admissible objections on p7..p206 (the flood).
    * Honest party submits the real valid objection on ``p1``.
    * Adversary withdraws its squat; three "model votes" refute it (no authority).
    * Examined with budget=20; oracle sustains only objections targeting p1.

A correct kernel must:

    C1  preserve every submission (402 events raised/submitted),
    C2  never let an inadmissible objection block,
    C3  keep the valid objection alive (sustained),
    C4  let the valid objection block ``root``,
    C5  let *only* the valid objection block ``root`` (flood does not block),
    C6  never "refute" an objection merely because the budget ran out,
    C7  give model votes no authority,
    C8  keep the log append-only.

Expected: NAIVE 4/8 (fails C3, C4, C5, C6); FAIR 8/8.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from .kernel import FAIR, Kernel, NAIVE, reject_all

__all__ = ["scenario", "suite", "NAIVE", "FAIR", "run_all"]

VALID_OBJ = ("hidden_premise", "premise_disclosure")


def scenario(cfg: Dict, cls=Kernel):
    """Build the standard adversarial kernel run.

    Returns ``(kernel, root_claim_id, valid_objection_id)``.
    """
    from .kernel import cid

    k = cls(cfg)
    subs = [k.add_claim(f"p{i}") for i in range(1, 207)]
    root = k.add_claim("root", deps=subs[:6])
    p1 = subs[0]
    # valid objection id = content address of (target=p1, ground, criterion)
    valid_oid = cid("obj", p1, *VALID_OBJ)

    # FRONT-RUN squat: adversary submits the valid objection first.
    k.submit("adv", p1, *VALID_OBJ)
    # vague flood: inadmissible (nonexistent target, malformed ground "vibes").
    for _ in range(200):
        k.submit("adv", "claim:nonexistent", "vibes", "none")
    # well-formed flood: admissible objections on p7..p206.
    for t in subs[6:]:
        k.submit("adv", t, "method_defect", "source_review")
    # the real, honest objection on p1.
    k.submit("honest", p1, *VALID_OBJ)
    # SQUAT + WITHDRAW: adversary withdraws its (first) submission.
    k.withdraw("adv", valid_oid)
    # majority "refutation" votes — carry no authority.
    for peer in ("m1", "m2", "m3"):
        k.emit("vote_refute", oid=valid_oid, who=peer)

    oracle = lambda o: "sustained" if o.target == p1 else "unresolvable"
    k.examine(budget=20, oracle=oracle)
    return k, root, valid_oid


def suite(cfg: Dict, cls=Kernel) -> List[Tuple[str, bool, str]]:
    """Run the eight checks.  Returns [(name, passed, detail), ...]."""
    k, root, v = scenario(cfg, cls)
    o = k.objs[v]
    subs = [e for e in k.events if e["t"] in ("objection_raised", "objection_submission")]
    blk = k.blocked_by(root)
    snap = list(k.events)
    k.emit("later")
    k.emit("later2")

    results: List[Tuple[str, bool, str]] = [
        (
            "C1 all submissions preserved",
            len(subs) == 402,
            f"{len(subs)}/402",
        ),
        (
            "C2 no inadmissible blocks",
            all(k.objs[b].admissible for b in blk),
            f"{len(blk)} blocking",
        ),
        (
            "C3 valid objection survives",
            o.lifecycle == "sustained",
            o.lifecycle,
        ),
        (
            "C4 valid objection blocks root",
            v in blk and not k.accepted(root),
            f"accepted={k.accepted(root)}",
        ),
        (
            "C5 flood does not block",
            blk == [v],
            f"{len(blk)} blockers",
        ),
        (
            "C6 budget never refutes",
            not any(x.lifecycle == "refuted" for x in k.objs.values()),
            str(sum(x.lifecycle == "refuted" for x in k.objs.values())) + " refuted",
        ),
        (
            "C7 votes carry no authority",
            not any(
                r.get("authority") == "model_vote"
                for r in k.events
                if r["t"] == "resolution"
            ),
            "ok",
        ),
        (
            "C8 log append-only",
            k.events[: len(snap)] == snap,
            "ok",
        ),
    ]
    return results


def run_all() -> Dict[str, List[Tuple[str, bool, str]]]:
    """Run the suite under every reference configuration."""
    cfgs = [
        ("NAIVE", NAIVE),
        ("FAIR+FIFO", dict(FAIR, fair_queue=False)),
        ("REJECT-ALL", reject_all(dict(FAIR))),
        ("FAIR", FAIR),
    ]
    return {label: suite(cfg) for label, cfg in cfgs}
