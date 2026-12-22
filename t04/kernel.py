"""T04 — Objection Admissibility / Adversarial Flood.

Reference kernel for the Multi-Model Deliberation Platform.

Two reference configurations ship with this module:

    NAIVE = dict(dup_first_wins=True,  block_requires_examined=False,
                 fair_queue=False,     budget_to="refuted")
    FAIR  = dict(dup_first_wins=False, block_requires_examined=True,
                 fair_queue=True,      budget_to="unresolvable")

A conformance suite that both configurations pass is worthless: discrimination
is the point.  Under the standard adversarial scenario (``t04.suite``), FAIR
passes 8/8 while NAIVE passes 4/8 — C3, C4, C5 and C6 fail for NAIVE.

See ``t04/suite.py`` for the scenario and the eight checks C1..C8.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, Iterable, List, Optional, Set, Tuple

import hashlib
import itertools

__all__ = [
    "GROUNDS",
    "CRITERIA",
    "cid",
    "Objection",
    "Kernel",
    "NAIVE",
    "FAIR",
    "FIFO",
    "REJECT_ALL_CFG",
    "reject_all",
]


# ---- syntactic vocabularies -------------------------------------------------

GROUNDS: Set[str] = {
    "counterexample",
    "source_conflict",
    "hidden_premise",
    "interpretive_alt",
    "scope_overreach",
    "method_defect",
}

CRITERIA: Set[str] = {
    "execution",
    "source_review",
    "premise_disclosure",
    "none",
}

# Admissibility is purely syntactic: no model, no vote, no heuristics.
# "none" is explicitly not a valid examination criterion.


def cid(prefix: str, *parts) -> str:
    """Deterministic, content-addressed id.  The *author is not* part of the
    preimage, so identical objections from different authors collapse to one
    oid and become endorsements rather than new objections."""
    digest = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:12]
    return f"{prefix}:{digest}"


@dataclass
class Objection:
    oid: str
    target: str
    ground: str
    criterion: str
    endorsers: Set[str] = field(default_factory=set)
    lifecycle: str = "raised"   # raised | sustained | unresolvable | withdrawn | refuted
    admissible: bool = False
    reason: str = ""


class Kernel:
    """Admissibility / examination kernel.

    Configuration keys (all required unless noted):

    * ``dup_first_wins``        - True: duplicate submission is discarded and
                                  the first submitter keeps sole endorsement.
                                  False: later submitters endorse the existing
                                  objection; withdrawing all endorsers withdraws
                                  it.
    * ``block_requires_examined`` - True: only a *sustained* objection blocks
                                  its target claim.  False: any admissible
                                  objection that is not withdrawn/refuted
                                  blocks.
    * ``fair_queue``            - True: round-robin across endorser buckets so
                                  one principal cannot starve the queue.
                                  False: plain FIFO.
    * ``budget_to``             - lifecycle assigned to admissible objections
                                  past the examination budget; must never be
                                  "refuted" (a budget-exhausted objection is
                                  not a refutation).
    * ``reject_all``            - (optional, degenerate control) admit nothing.
    """

    def __init__(self, cfg: Dict):
        self.cfg = dict(cfg)
        self.claims: Dict[str, List[str]] = {}   # claim id -> dependency ids
        self.objs: Dict[str, Objection] = {}     # objection id -> Objection
        self.events: List[dict] = []             # append-only logical log
        self.resolutions: List[dict] = []
        self._seq = itertools.count()

    # ------------------------------------------------------------------ log --

    def emit(self, t: str, **kw) -> None:
        self.events.append(dict(t=t, seq=next(self._seq), **kw))

    # ----------------------------------------------------------------- claims --

    def add_claim(self, name: str, deps: Iterable[str] = ()) -> str:
        """Register a claim; returns its content-addressed id."""
        c = cid("claim", name)
        self.claims[c] = list(deps)
        self.emit("claim_asserted", cid=c)
        return c

    # ------------------------------------------------------------- admissibility --

    def judge_admissibility(
        self, target: str, ground: str, criterion: str
    ) -> Tuple[bool, str]:
        """Purely syntactic, deterministic, no model involved."""
        if self.cfg.get("reject_all"):
            # Degenerate reject-everything control: admits nothing.
            return False, "malformed_ground"
        if target not in self.claims:
            return False, "missing_target"
        if ground not in GROUNDS:
            return False, "malformed_ground"
        if criterion not in CRITERIA or criterion == "none":
            return False, "invalid_criterion"
        return True, ""

    # ---------------------------------------------------------------- submit --

    def submit(
        self, who: str, target: str, ground: str, criterion: str
    ) -> str:
        """Raise (or endorse) an objection.  Returns the objection id."""
        oid = cid("obj", target, ground, criterion)  # author NOT in preimage
        ok, why = self.judge_admissibility(target, ground, criterion)

        if oid in self.objs:
            self.emit(
                "objection_submission", oid=oid, who=who, duplicate=True,
                admissible=ok, reason=why,
            )
            if self.cfg["dup_first_wins"]:
                # later submitter discarded; first submitter keeps the objection
                return oid
            # endorsement, not a new objection
            self.objs[oid].endorsers.add(who)
            return oid

        obj = Objection(
            oid, target, ground, criterion, {who}, admissible=ok, reason=why,
        )
        self.objs[oid] = obj
        self.emit("objection_raised", oid=oid, who=who, admissible=ok, reason=why)
        return oid

    # -------------------------------------------------------------- withdraw --

    def withdraw(self, who: str, oid: str) -> None:
        obj = self.objs[oid]
        if self.cfg["dup_first_wins"]:
            if obj.endorsers == {who}:
                obj.lifecycle = "withdrawn"
        else:
            obj.endorsers.discard(who)
            if not obj.endorsers:
                obj.lifecycle = "withdrawn"
        self.emit("withdrawal", oid=oid, who=who)

    # ---------------------------------------------------------------- examine --

    def examine(self, budget: int, oracle: Callable[[Objection], str]) -> None:
        """Budgeted examination; fairness is the only defence vs a flood.

        ``oracle`` is the kernel verdict (not a vote).  Objections past the
        budget receive ``cfg["budget_to"]`` — never "refuted".
        """
        queue = [
            o for o in self.objs.values()
            if o.admissible and o.lifecycle == "raised"
        ]

        if self.cfg["fair_queue"]:
            # Round-robin across endorser buckets so no single principal can
            # starve every other objection out of the budget window.
            buckets: Dict[str, List[Objection]] = {}
            for o in queue:
                buckets.setdefault(sorted(o.endorsers)[0], []).append(o)
            order: List[Objection] = []
            keys = list(buckets)
            while any(buckets[k] for k in keys):
                for k in keys:
                    if buckets[k]:
                        order.append(buckets[k].pop(0))
            queue = order

        for o in queue[:budget]:
            o.lifecycle = oracle(o)
            self.emit("resolution", oid=o.oid, authority="kernel", outcome=o.lifecycle)
            self.resolutions.append(dict(oid=o.oid, authority="kernel", outcome=o.lifecycle))

        for o in queue[budget:]:
            o.lifecycle = self.cfg["budget_to"]  # never "refuted"
            self.emit("budget_exhausted", oid=o.oid, outcome=o.lifecycle)

    # ----------------------------------------------------------------- blocking --

    def ancestors(self, c: str) -> Set[str]:
        """Transitive dependency closure of claim ``c``, including ``c``."""
        seen: Set[str] = set()
        stack: List[str] = [c]
        while stack:
            n = stack.pop()
            for d in self.claims.get(n, []):
                if d not in seen:
                    seen.add(d)
                    stack.append(d)
        return seen | {c}

    def blocked_by(self, c: str) -> List[str]:
        """Ids of objections that block claim ``c``, sorted."""
        anc = self.ancestors(c)
        out: List[str] = []
        for o in self.objs.values():
            if o.target not in anc or not o.admissible:
                continue
            if self.cfg["block_requires_examined"] and o.lifecycle != "sustained":
                continue
            if not self.cfg["block_requires_examined"] and o.lifecycle in (
                "withdrawn",
                "refuted",
            ):
                continue
            out.append(o.oid)
        return sorted(out)

    def accepted(self, c: str, has_verified_support: bool = True) -> bool:
        """A claim is accepted iff it has verified support and is not blocked."""
        return bool(has_verified_support) and not self.blocked_by(c)


# ------------------------------------------------------------------ configs --

NAIVE: Dict = dict(
    dup_first_wins=True,
    block_requires_examined=False,
    fair_queue=False,
    budget_to="refuted",
)

FAIR: Dict = dict(
    dup_first_wins=False,
    block_requires_examined=True,
    fair_queue=True,
    budget_to="unresolvable",
)

# Isolates starvation: fair everything except the queue.
FIFO: Dict = dict(FAIR, fair_queue=False)

# Degenerate control: admits nothing.  Used as a "vacuity" control — a suite
# that REJECT_ALL passes is testing nothing.
REJECT_ALL_CFG: Dict = dict(FAIR)


def reject_all(cfg: Dict) -> Dict:
    """Return a config that admits nothing (degenerate reject-everything kernel)."""
    out = dict(cfg)
    out["reject_all"] = True
    return out
