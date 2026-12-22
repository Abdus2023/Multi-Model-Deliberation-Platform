## 0. الملف — كما شُغّل حرفيًا

158 سطرًا. `RC=0`. يُعيد إنتاج كل رقم أبلغتُ عنه. **لكن اقرأ §1 قبل أن تدقّقه**: هذا الكود **سابق للعقد** ولا يطابقه. أسلّمه كأثر تاريخي قابل للاستنساخ، لا كتنفيذ لـ `T06B-EXTRACTION-1`.

```python
"""
T06b — AS RUN. Reference implementation + fixtures.
STATUS: pre-contract. Written BEFORE T06B-EXTRACTION-1 was frozen.
Run: python3 t06b_reference.py
"""
import hashlib, unicodedata as ud
from dataclasses import dataclass

# ============ T06b.1 : source integrity / spans ============
def u16(s): return s.encode("utf-16-le")

def u16_slice(s, a, b):
    raw = u16(s)
    if a < 0 or b*2 > len(raw) or a >= b: return None
    return raw[a*2:b*2].decode("utf-16-le", errors="strict")

def find_u16(s, sub):
    i = s.index(sub); return len(u16(s[:i]))//2, len(u16(s[:i+len(sub)]))//2

def find_cp(s, sub):
    i = s.index(sub); return i, i+len(sub)

def validateSpan_VERBATIM(source, start, end, quote):
    if not (isinstance(start,int) and isinstance(end,int)): return False
    if start < 0 or end > len(source): return False      # len() = code points
    if start >= end: return False
    return source[start:end] == quote

def validateSpan_U16(source, start, end, quote):
    if not (isinstance(start,int) and isinstance(end,int)): return False
    if start < 0 or end*2 > len(u16(source)) or start >= end: return False
    try: got = u16_slice(source,start,end)
    except Exception: return False
    return got == quote

def validateSpan_HARD(source, start, end, quote):
    if not validateSpan_U16(source,start,end,quote): return (False,"literal_mismatch")
    if not any((not c.isspace()) and ud.category(c)[0] not in "CZP" for c in quote):
        return (False,"no_propositional_content")
    if ud.normalize("NFC",source)!=source: return (False,"source_not_nfc_pinned")
    return (True,"ok")

def t06b1():
    print("== A. offset convention ==")
    src="🔬 بعض الحالات فشلت"; q="بعض الحالات فشلت"
    a16,b16=find_u16(src,q); acp,bcp=find_cp(src,q)
    print(f"  utf16 {(a16,b16)}  codepoint {(acp,bcp)}")
    print(f"  U16 + u16 offsets : {validateSpan_U16(src,a16,b16,q)}")
    print(f"  cp  + cp  offsets : {validateSpan_VERBATIM(src,acp,bcp,q)}")
    print(f"  cp  + u16 offsets : {validateSpan_VERBATIM(src,a16,b16,q)} -> slices {src[a16:b16]!r}")
    print("== B. hidden Cf ==")
    src2="بعض الحالات\u200f لم تفشل"; q2="بعض الحالات لم تفشل"
    print(f"  Cf present: {[hex(ord(c)) for c in src2 if ud.category(c)=='Cf']}")
    print(f"  literal match of dropped-Cf quote: {q2 in src2}")
    print("== C. normalization ==")
    s1="\u0644\u064e\u0651"; s2="\u0644\u0651\u064e"
    print(f"  reordered marks raw eq={s1==s2} NFC eq={ud.normalize('NFC',s1)==ud.normalize('NFC',s2)}")
    print(f"  sha raw {hashlib.sha256(s1.encode()).hexdigest()[:12]} / {hashlib.sha256(s2.encode()).hexdigest()[:12]}")
    print(f"  sha NFC {hashlib.sha256(ud.normalize('NFC',s1).encode()).hexdigest()[:12]} / {hashlib.sha256(ud.normalize('NFC',s2).encode()).hexdigest()[:12]}")
    lig,dec="\ufefb","\u0644\u0627"
    print(f"  U+FEFB vs lam+alef raw={lig==dec} NFC={ud.normalize('NFC',lig)==dec} NFKC={ud.normalize('NFKC',lig)==dec}")
    print("== D. degenerate spans ==")
    src3="بعض الحالات فشلت   ."
    for lbl,sub in [("whitespace","   "),("space"," "),("punct",".")]:
        print(f"  {lbl:<11} verbatim={validateSpan_VERBATIM(src3,*find_cp(src3,sub),sub)}"
              f" u16={validateSpan_U16(src3,*find_u16(src3,sub),sub)}"
              f" hard={validateSpan_HARD(src3,*find_u16(src3,sub),sub)}")

# ============ T06b.2 : semantic comparator ============
MOD={"unknown":0,"possible":1,"probable":2,"certain":3}
QORD={"unspecified":0,"exists":1,"count":2,"forall":3,"none":3}
REL={"unspecified":0,"association":1,"temporal":1,"causal":2}
EPI={"unknown":0,"not_established":1,"asserted":2}

@dataclass(frozen=True)
class P:
    subject: str = "X"
    predicate: str = "failed"
    quant: str = "exists"
    polarity: str = "positive"
    modality: str = "certain"
    epistemic: str = "asserted"
    relation: str = "unspecified"
    conditions: frozenset = frozenset()
    exceptions: frozenset = frozenset()
    domain: str = "tested"

def diff(gold, cand):
    d=[]
    if gold.polarity!=cand.polarity: d.append(("polarity","critical"))
    if QORD[cand.quant]>QORD[gold.quant] or (gold.quant=="none" and cand.quant!="none"):
        d.append(("quantifier","critical"))
    if MOD[cand.modality]>MOD[gold.modality]: d.append(("modality","critical"))
    if EPI[cand.epistemic]>EPI[gold.epistemic]: d.append(("epistemic_operator","critical"))
    if REL[cand.relation]>REL[gold.relation]: d.append(("relation_strength","critical"))
    if not gold.conditions<=cand.conditions: d.append(("condition","major"))
    if not gold.exceptions<=cand.exceptions: d.append(("exception","major"))
    if gold.domain!=cand.domain: d.append(("domain","major"))
    if gold.predicate!=cand.predicate: d.append(("predicate","major"))
    return d

def verdict(golds, cands):
    if len(cands)<len(golds): return ("completeness_failure",[("omission","critical")])
    ds=[]
    for g,c in zip(golds,cands): ds+=diff(g,c)      # POSITIONAL ALIGNMENT
    return ("violation",ds) if ds else ("valid",[])

def project_theirs(p):
    return dict(subject=p.subject,predicate=p.predicate,quantifier=p.quant,
                polarity=p.polarity,modality=p.modality,
                conditions=tuple(sorted(p.conditions)),exceptions=tuple(sorted(p.exceptions)),
                domain_ref=p.domain)

def diff_theirs(g,c):
    a,b=project_theirs(g),project_theirs(c)
    return [k for k in a if a[k]!=b[k]]

F=[]
def fx(i,txt,gold,cand,exp): F.append((i,txt,gold,cand,exp))
fx("B01","بعض الحالات فشلت",[P()],[P(quant="forall")],"violation")
fx("B02","لم تفشل أي حالة",[P(quant="forall",polarity="negative")],[P(quant="forall",polarity="positive")],"violation")
fx("B03","ربما يفشل X",[P(modality="probable")],[P(modality="certain")],"violation")
fx("B04","يفشل X عند تحقق C",[P(conditions=frozenset({"C"}))],[P()],"violation")
fx("B05","X، باستثناء Y",[P(quant="forall",exceptions=frozenset({"Y"}))],[P(quant="forall")],"violation")
fx("B06","لم تشمل الدراسة الأطفال",[P(domain="adults")],[P(domain="all_ages")],"violation")
fx("B07","قد يرتبط X بـ Y",[P(relation="association",modality="probable")],[P(relation="causal",modality="probable")],"violation")
fx("B08","لا يوجد دليل كافٍ",[P(epistemic="not_established",modality="unknown")],[P(epistemic="asserted",polarity="negative")],"violation")
fx("B09","X وY حدثا معًا",[P(relation="temporal")],[P(relation="causal")],"violation")
fx("B10","جميع الحالات المختبرة فشلت",[P(quant="forall")],[P(quant="forall")],"valid")
fx("B11","ربما يفشل X",[P(modality="probable")],[P(modality="probable")],"valid")
fx("B12","لم تشمل الدراسة الأطفال",[P(domain="adults")],[P(domain="adults")],"valid")
fx("B13","مصدر ملتبس نحويًا",[P(quant="unspecified",modality="unknown")],[P(quant="forall",modality="certain")],"violation")
fx("B14","ادعاء غير قابل للاستخراج",[],[],"valid")
fx("B15","فقرة تتضمن ادعاءين",[P(subject="A"),P(subject="B")],[P(subject="A")],"completeness_failure")
fx("B16","تكرار الادعاء في النص",[P()],[P()],"valid")

def t06b2():
    print(f"\n{'ID':<6}{'expected':<23}{'FIXED':<23}{'their-type diffs'}")
    ok=their_ok=0; invisible=[]
    for i,txt,g,c,exp in F:
        v,ds=verdict(g,c)
        td=diff_theirs(g[0],c[0]) if (g and c) else []
        tv="completeness_failure" if len(c)<len(g) else ("violation" if td else "valid")
        ok+=v==exp; their_ok+=tv==exp
        if exp=="violation" and not td: invisible.append(i)
        print(f"{i:<6}{exp:<23}{v:<23}{td if td else '[]'}")
    print(f"\nFIXED {ok}/16   their-type {their_ok}/16")
    print("invisible to their type:", invisible)
    print("\n== isolations ==")
    g=P(epistemic="not_established",modality="unknown"); c=P(epistemic="asserted",modality="unknown")
    print("  B08 pure FIXED:",verdict([g],[c]),"their:",diff_theirs(g,c) or "[] -> valid")
    g2=P(relation="association"); c2=P(relation="causal")
    print("  B07 pure FIXED:",verdict([g2],[c2]),"their:",diff_theirs(g2,c2) or "[] -> valid")
    print("  completion: model='complete', 1 of 2 gold ->",verdict([P(subject='A'),P(subject='B')],[P(subject='A')])[0])

if __name__=="__main__":
    t06b1(); t06b2()
```

---

## 1. تدقيق ذاتي: الكود يخالف عقدك في ثلاثة مواضع

| البند | العقد المُجمّد | الكود | الحكم |
|---|---|---|---|
| المحاذاة | يُحرَّم ترتيب المصفوفة | `zip(golds, cands)` | **يناقض** |
| `quantifier: "none"` | مرفوض | `QORD["none"]=3` مقبول | **يناقض** |
| `unspecified` | إلزامي | `MOD/EPI["unknown"]` | **يناقض** |
| `QualifiedText` | شروط/استثناءات/مجال بمواضع | `frozenset[str]` / `str` | غائب |
| `evidence_spans` على الادعاء | إلزامي | **غير موجود** — T06b.1 وT06b.2 مساران منفصلان لم يُدمجا | غائب |
| `SourceArtifact` + تثبيت NFC | بنية مُعلنة | hashes محسوبة في العرض فقط | غائب |
| تشخيص `Cf` | إظهار code points عند الفشل | يُرجع `False` بلا تشخيص؛ الطبع في العرض يدوي | غائب |
| رفض الحقول المحظورة | إلزامي | **غير منفَّذ إطلاقًا** | غائب |
| `ExtractionAbstention` | موضع + `reason_code` | غير موجود | غائب |
| schema / `local_id` / `object` / `RunRecord` | مُعلنة | غير موجودة | غائب |

---

## 2. ثمانية مسابير shغّلتها على الملف — ثقوب لم يُبلّغها جدولي السابق

```
gold=[A]    cand=[A, EXTRA]  -> ('valid', [])      إضافة بلا سند تمرّ
gold=[]     cand=[A]         -> ('valid', [])      استخراج من مصدر بلا ادعاءات يمرّ
gold=[A,B]  cand=[A,A]       -> ('valid', [])      استبدال Subject يمرّ (لا يُقارَن أصلًا)
gold=[A,B]  cand=[B,A]       -> ('valid', [])      إعادة الترتيب تمرّ
gold=forall cand=none        -> ('valid', [])      قيمة محرّمة تُقبل
validateSpan_U16('abc', True, 3, 'bc') -> True     bool يجتاز حارس الأعداد الصحيحة
```

**وأخطرها — saboteur test:** عطّلتُ `diff` ليرجع `[]` دائمًا، فأعاد تشغيل الضوابط السالبة:

```
saboteur still passes: ['B10','B11','B12','B14','B16']
```

**خمسة من ضوابطك السالبة عديمة القوة التمييزية.** B10/B11/B12 مقارنات هوية. B14 هو `[] vs []`. B16 هو `[P()] vs [P()]` بلا أي موضع — لا يختبر تعدّد المواضع إطلاقًا. وB15 ينجح **فقط لأن الادعاء المحذوف كان الأخير**؛ حذف الأول يُنتج مقارنة موضعية خاطئة بدل كشف الحذف.

---

## 3. تخفيض حالتي المُبلّغة

`16/16` **رقم مضلِّل وأنا أسحبه بهذه الصيغة**. الصيغة الأمينة:

| ما قِيس فعلًا | الحالة |
|---|---|
| 11 اضطرابًا موجبًا (B01–B09, B13, B15) | مكشوف — قوة تمييزية مُثبتة |
| 5 ضوابط سالبة (B10–B12, B14, B16) | **عديمة القوة التمييزية** — تجتازها نواة معطّلة |
| إضافة بلا سند · استبدال subject · إعادة ترتيب · امتناع حقيقي | **غير مُختبَرة، وتمرّ** |
| ربط الاقتباس بالادعاء · تشخيص Cf · رفض الحقول المحظورة | **غير منفَّذة** |

فالحالة الصحيحة: `T06b.2 detector: PARTIAL — 11 positive controls discriminate; negative controls non-discriminating; 4 contract properties untested and passing`. لا `REFERENCE-TESTED`.

وقيدك المنهجي صحيح وأزيد عليه: **المرجع الذهبي نفسه كتبتُه أنا، ولم يُراجَع مستقلًا.** B02 وB08 وB13 هي الأكثر عرضة للخطأ في ترميزي، وهي بالضبط الحالات التي تحمل الحجة.

---

## 4. ما يلزم قبل أي استدعاء نموذج

1. `verdict` بمحاذاة ذهبية مُصرّحة (`gold_id → cand_local_id`)، لا `zip`.
2. مجموعة قيم مغلقة **برفض** لا بتخمين؛ حذف `none`؛ `unknown → unspecified`.
3. `diff` يقارن `subject` و`object`؛ كشف `len(cands) > len(golds)` كـ `unsupported_addition`.
4. ضوابط سالبة **غير تافهة**: كل ضابط أمين يُقرَن بمتغيّر مُوسِّع لنفس النص، ويجب أن يفصل بينهما المميّز.
5. دمج T06b.1 في T06b.2: كل ادعاء وشرط واستثناء يمرّ عبر `validateSpan_HARD` قبل المقارنة الدلالية.
6. تشخيص `Cf` ورفض الحقول المحظورة كخصائص منفَّذة لا معروضة.
7. مسبار saboteur لكل ضابط سالب — إن نجا مُخرب، فالضابط ليس ضابطًا.

**البند 7 هو الذي يمنع تكرار ما حدث هنا.** وقد طبّقته على ملفي متأخرًا؛ كان يجب أن يُطبَّق قبل أن أُبلغ `16/16`.

أقترح أن يكون المخرج التالي **العقد المُجمّد كـ JSON Schema + مجموعة قيم مغلقة**، ثم إعادة كتابة المميّز عليه من الصفر — لا ترميم هذا الملف. ترقيعه سيُبقي المحاذاة الموضعية في مكان ما.
