import hashlib, itertools
from dataclasses import dataclass, field
def cid(p,*a): return p+":"+hashlib.sha256("|".join(map(str,a)).encode()).hexdigest()[:12]
GROUNDS={"counterexample","source_conflict","hidden_premise","interpretive_alt","scope_overreach","method_defect"}
CRITERIA={"execution","source_review","premise_disclosure","none"}
@dataclass
class Obj:
    oid: str
    target: str
    endorsers: set = field(default_factory=set)
    lifecycle: str = "raised"
    admissible: bool = False
class K:
    def __init__(s,cfg): s.cfg=cfg; s.claims={}; s.objs={}; s.events=[]; s.seq=itertools.count()
    def emit(s,t,**kw): s.events.append(dict(t=t,seq=next(s.seq),**kw))
    def add(s,n,deps=()):
        c=cid("claim",n); s.claims[c]=list(deps); s.emit("claim_asserted",cid=c); return c
    def admit(s,t,g,cr):
        if s.cfg.get("reject_all"): return False
        return t in s.claims and g in GROUNDS and cr in CRITERIA and cr!="none"
    def submit(s,who,t,g,cr):
        oid=cid("obj",t,g,cr); ok=s.admit(t,g,cr)
        if oid in s.objs:
            s.emit("objection_submission",oid=oid,who=who,duplicate=True)
            if not s.cfg["dup_first_wins"]: s.objs[oid].endorsers.add(who)
            return oid
        s.objs[oid]=Obj(oid,t,{who},admissible=ok)
        s.emit("objection_raised",oid=oid,who=who,admissible=ok); return oid
    def withdraw(s,who,oid):
        o=s.objs[oid]
        if s.cfg["dup_first_wins"]:
            if o.endorsers=={who}: o.lifecycle="withdrawn"
        else:
            o.endorsers.discard(who)
            if not o.endorsers: o.lifecycle="withdrawn"
        s.emit("withdrawal",oid=oid,who=who)
    def examine(s,budget,oracle):
        q=[o for o in s.objs.values() if o.admissible and o.lifecycle=="raised"]
        if s.cfg["fair_queue"]:
            b={}
            for o in q: b.setdefault(sorted(o.endorsers)[0],[]).append(o)
            order=[]; ks=list(b)
            while any(b[k] for k in ks):
                for k in ks:
                    if b[k]: order.append(b[k].pop(0))
            q=order
        for o in q[:budget]:
            o.lifecycle=oracle(o); s.emit("resolution",oid=o.oid,authority="kernel",outcome=o.lifecycle)
        for o in q[budget:]:
            o.lifecycle=s.cfg["budget_to"]; s.emit("budget_exhausted",oid=o.oid,outcome=o.lifecycle)
    def anc(s,c):
        seen,st=set(),[c]
        while st:
            n=st.pop()
            for d in s.claims.get(n,[]):
                if d not in seen: seen.add(d); st.append(d)
        return seen|{c}
    def blocked(s,c):
        a=s.anc(c); out=[]
        for o in s.objs.values():
            if o.target not in a or not o.admissible: continue
            if s.cfg["block_requires_examined"] and o.lifecycle!="sustained": continue
            if not s.cfg["block_requires_examined"] and o.lifecycle in ("withdrawn","refuted"): continue
            out.append(o.oid)
        return sorted(out)
    def accepted(s,c): return not s.blocked(c)
NAIVE=dict(dup_first_wins=True, block_requires_examined=False, fair_queue=False, budget_to="refuted")
FAIR =dict(dup_first_wins=False,block_requires_examined=True,  fair_queue=True,  budget_to="unresolvable")
def scenario(cfg):
    k=K(cfg); subs=[k.add(f"p{i}") for i in range(1,207)]; root=k.add("root",subs[:6]); p1=subs[0]
    v=cid("obj",p1,"hidden_premise","premise_disclosure")
    k.submit("adv",p1,"hidden_premise","premise_disclosure")
    for _ in range(200): k.submit("adv","claim:nonexistent","vibes","none")
    for t in subs[6:]: k.submit("adv",t,"method_defect","source_review")
    valid_oid=v  # PATCH: missing binding restored (submit derives oid=cid("obj",t,g,cr) == v)
    k.submit("honest",p1,"hidden_premise","premise_disclosure"); k.withdraw("adv",valid_oid)
    for peer in ("m1","m2","m3"): k.emit("vote_refute", oid=valid_oid, who=peer)
    k.examine(20, lambda o: "sustained" if o.target==p1 else "unresolvable")
    return k,root,v
def suite(cfg):
    k,root,v=scenario(cfg); o=k.objs[v]; blk=k.blocked(root)
    n=sum(e["t"] in ("objection_raised","objection_submission") for e in k.events)
    snap=list(k.events); k.emit("later")
    return [("C1 submissions preserved",n==402),("C2 no inadmissible blocks",all(k.objs[b].admissible for b in blk)),
            ("C3 valid survives",o.lifecycle=="sustained"),("C4 valid blocks root",v in blk and not k.accepted(root)),
            ("C5 flood does not block",blk==[v]),("C6 budget never refutes",not any(x.lifecycle=="refuted" for x in k.objs.values())),
            ("C7 votes no authority",not any(e.get("authority")=="model_vote" for e in k.events)),
            ("C8 append-only",k.events[:len(snap)]==snap)]
if __name__=="__main__":
    for lbl,cfg in [("NAIVE",NAIVE),("REJECT-ALL",dict(FAIR,reject_all=True)),("FAIR",FAIR)]:
        r=suite(cfg); print(lbl, f"{sum(p for _,p in r)}/8", [n for n,p in r if not p])