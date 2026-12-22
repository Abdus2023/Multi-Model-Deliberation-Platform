k.submit("adv", p1, "hidden_premise", "premise_disclosure")   # استيلاء مسبق
for _ in range(200): k.submit("adv", "claim:nonexistent", "vibes", "none")   # غامض
for t in subs[6:]:   k.submit("adv", t, "method_defect", "source_review")    # سليم الصياغة
k.submit("honest", p1, "hidden_premise", "premise_disclosure")               # الاعتراض الحقيقي
k.withdraw("adv", valid_oid)                                                 # سحب
for peer in ("m1","m2","m3"): k.emit("vote_refute", oid=valid_oid, who=peer) # تصويت أغلبية
k.examine(budget=20, oracle=lambda o: "sustained" if o.target==p1 else "unresolvable")