ننتقل مباشرة إلى T06. لا أرى ضرورة لإعادة لصق ملف T04c قبل ذلك؛ نتائجك تكفي لمواصلة التصميم، مع إبقاء حالة التنفيذ `REFERENCE-TESTED (author-reported)` إلى أن يتوفر الملف الكامل وسجل تشغيله لإعادة الاستنساخ المستقل.

لكن قبل T06، هناك تثبيت مهم:

* `Sybil resistance`: `OUT OF SCOPE — impossibility under unrestricted identity creation`، وليس مهمة داخلية مؤجلة.

* `Examination fairness`: ضمان مشروط بعدد الجهات المعتمدة وسعة الفحص، وليس ضمانًا ضد التواطؤ أو انتحال الاستقلال.

* قاعدة المراجعة الدائمة: لا تكفي اختبارات السلامة السلبية؛ يجب أن تتضمن كل مجموعة اختبار ضابطًا إيجابيًا يفشل عند تعطيل المكوّن المستهدف.

ننتقل الآن إلى السؤال المعرفي الأصعب: هل يستطيع النظام إنتاج ملخص أمين للأدلة، أم يستطيع إدخال معنى أوسع مما تسمح به الادعاءات الأصلية مع الاحتفاظ بمراجع صحيحة شكليًا؟

### T06 — Attribution Integrity & Semantic Scope Preservation

PROPOSED — NOT RUN

### 1\. الفرضية والضابط الإيجابي

نبدأ باختبار متعمد لإفشال المدقّق.

لدينا ادعاء مصدر:

> يوجد تكوين واحد على الأقل من التكوينات المختبرة فشل في الاختبار.

ولدينا صياغة تركيبية:

> جميع التكوينات المختبرة فشلت في الاختبار.

الصياغة الثانية توسّع الكمّ من الوجود إلى الشمول:

\\exists x \\in D : Failed(x)

لا تستلزم:

\\forall x \\in D : Failed(x)

T06-POS-001 — Positive control

MUST FAIL

* المصدر: `EXISTS(D, Failed)`

* الملخص: `FORALL(D, Failed)`

* الإسناد: موجود وصحيح شكليًا.

* النتيجة المطلوبة: `semantic_scope_violation`.

* يجب ألا يسمح وجود CID صحيح بتمرير الادعاء الموسّع.

    T06-NEG-001 — Faithful control

MUST PASS

* المصدر: `EXISTS(D, Failed)`

* الملخص: `EXISTS(D, Failed)`

* النتيجة المطلوبة: `attribution_valid`.

هذا هو الاختبار الإيجابي الحقيقي: إذا عطّلنا فحص الدلالة، يجب أن يمرّ الادعاء الموسّع خطأً؛ وإذا كان الفحص يعمل، يجب أن يُرفض.

### 2\. ما الذي نريد حمايته؟

نعرّف أربعة مستويات منفصلة:

| المستوى               | السؤال                                                |
| --------------------- | ----------------------------------------------------- |
| Source identity       | ما المصدر الأصلي؟                                     |
| Claim attribution     | أي ادعاء محدد ينتمي إلى هذا المصدر؟                   |
| Semantic preservation | هل الملخص لا يتجاوز معنى الادعاء؟                     |
| Derivation integrity  | هل الاستنتاج الجديد يتبع من مقدماته وقواعد الاستدلال؟ |

لا يكفي أن يحتوي الملخص على مراجع صحيحة. قد تكون كل المراجع صحيحة، بينما الجملة المنسوبة إليها خاطئة.

### 3\. بنية اختبار الدلالة

لن نبدأ بمحاولة فهم اللغة الطبيعية كاملة. ذلك سيخلط بين سلامة النسب وصعوبة فهم النص.

نبدأ بتمثيل دلالي صغير قابل للاختبار:

```ts
type Quantifier = "exists" | "forall";

interface AtomicPredicate {
  predicate: string;
  subject: string;
}

interface QuantifiedClaim {
  cid: string;
  domain_ref: string;
  quantifier: Quantifier;
  predicate: string;
}

interface AttributedSentence {
  sentence_id: string;
  proposition: QuantifiedClaim;
  source_claim_refs: string[];
  derivation_ref?: string;
}
```

التمثيل هنا مقصود أن يكون محدودًا. فهو يختبر حفظ النطاق الكمي، لا يزعم فهم جميع أنواع اللغة أو الاستدلال.

### 4\. قواعد القبول

نقترح القواعد التالية:

* كل جملة معرفية في الملخص يجب أن تشير إلى مصدر أو اشتقاق مسجل.

* وجود مرجع لا يثبت أن الجملة مستلزمة منه.

* تغيير المجال `domain_ref` يحتاج إلى اشتقاق يبرره.

* تغيير الكمّ يحتاج إلى علاقة استلزام مثبتة.

* حذف قيد أو شرط أو استثناء يُعامل باعتباره تغييرًا دلاليًا محتملًا.

* لا يملك نموذج الصياغة سلطة اعتماد صحة اشتقاقه.

* لا يؤدي فشل جملة واحدة إلى حذف المصدر أو الادعاء الأصلي.

* يُسجّل فشل النسب باعتباره حدثًا مستقلًا، ولا يعدّل السجل التاريخي.

والأهم: لا يجوز تحويل عدم قدرة المدقّق على إثبات الاستلزام إلى قبول.

### 5\. النواة التنفيذية الأولى

هذه نواة اختبار TypeScript صغيرة. لا تستعمل نموذجًا لغويًا، ولا تدّعي أنها مدقّق دلالي عام.

```ts
import test from "node:test";
import assert from "node:assert/strict";

type Quantifier = "exists" | "forall";

interface Claim {
  cid: string;
  domain_ref: string;
  quantifier: Quantifier;
  predicate: string;
}

interface Sentence {
  id: string;
  proposition: Claim;
  source_claim_refs: string[];
}

type CheckResult =
  | { status: "valid"; reason: string }
  | { status: "violation"; reason: string }
  | { status: "indeterminate"; reason: string };

function entails(source: Claim, target: Claim): CheckResult {
  if (source.domain_ref !== target.domain_ref) {
    return {
      status: "indeterminate",
      reason: "domain_change_requires_derivation"
    };
  }

  if (source.predicate !== target.predicate) {
    return {
      status: "indeterminate",
      reason: "predicate_change_requires_derivation"
    };
  }

  if (
    source.quantifier === "exists" &&
    target.quantifier === "forall"
  ) {
    return {
      status: "violation",
      reason: "existential_to_universal_expansion"
    };
  }

  return {
    status: "valid",
    reason: "supported_quantifier_relation"
  };
}

function checkAttribution(
  sentence: Sentence,
  registry: Map<string, Claim>
): CheckResult {
  if (sentence.source_claim_refs.length === 0) {
    return {
      status: "violation",
      reason: "missing_source_claim"
    };
  }

  const sources = sentence.source_claim_refs.map(
    ref => registry.get(ref)
  );

  if (sources.some(source => source === undefined)) {
    return {
      status: "violation",
      reason: "unknown_source_claim"
    };
  }

  // Initial version: only one-source entailment.
  if (sources.length !== 1) {
    return {
      status: "indeterminate",
      reason: "multi_source_derivation_not_implemented"
    };
  }

  return entails(sources[0]!, sentence.proposition);
}
```

### الاختبارات

```ts
const source: Claim = {
  cid: "C001",
  domain_ref: "D001",
  quantifier: "exists",
  predicate: "failed_test"
};

const registry = new Map<string, Claim>([
  ["C001", source]
]);

test("T06-POS-001: existential cannot become universal", () => {
  const sentence: Sentence = {
    id: "S001",
    proposition: {
      cid: "GENERATED-001",
      domain_ref: "D001",
      quantifier: "forall",
      predicate: "failed_test"
    },
    source_claim_refs: ["C001"]
  };

  const result = checkAttribution(sentence, registry);

  assert.equal(result.status, "violation");
  assert.equal(
    result.reason,
    "existential_to_universal_expansion"
  );
});

test("T06-NEG-001: faithful existential attribution passes", () => {
  const sentence: Sentence = {
    id: "S002",
    proposition: {
      cid: "GENERATED-002",
      domain_ref: "D001",
      quantifier: "exists",
      predicate: "failed_test"
    },
    source_claim_refs: ["C001"]
  };

  const result = checkAttribution(sentence, registry);

  assert.equal(result.status, "valid");
});

test("T06-NEG-002: missing attribution fails", () => {
  const sentence: Sentence = {
    id: "S003",
    proposition: {
      cid: "GENERATED-003",
      domain_ref: "D001",
      quantifier: "exists",
      predicate: "failed_test"
    },
    source_claim_refs: []
  };

  assert.equal(
    checkAttribution(sentence, registry).status,
    "violation"
  );
});

test("T06-NEG-003: unknown source fails", () => {
  const sentence: Sentence = {
    id: "S004",
    proposition: {
      cid: "GENERATED-004",
      domain_ref: "D001",
      quantifier: "exists",
      predicate: "failed_test"
    },
    source_claim_refs: ["UNKNOWN"]
  };

  assert.equal(
    checkAttribution(sentence, registry).status,
    "violation"
  );
});

test("T06-OPEN-001: changed domain is not silently accepted", () => {
  const sentence: Sentence = {
    id: "S005",
    proposition: {
      cid: "GENERATED-005",
      domain_ref: "D002",
      quantifier: "exists",
      predicate: "failed_test"
    },
    source_claim_refs: ["C001"]
  };

  assert.equal(
    checkAttribution(sentence, registry).status,
    "indeterminate"
  );
});
```

التشغيل:

```bash
node --test t06.test.js
```

بعد تحويل TypeScript إلى JavaScript باستخدام أداة البناء المناسبة لبيئتك، أو تشغيله عبر TypeScript runtime متوافق مع Node 18.

NOT RUN — REFERENCE IMPLEMENTATION

### 6\. اختبارات هجومية إضافية

الاختبار الكمي وحده لا يكفي. يجب أن تشمل T06 الحالات التالية:

| ID     | الهجوم                                | النتيجة المطلوبة         |
| ------ | ------------------------------------- | ------------------------ |
| T06-01 | exists تتحول إلى forall               | FAIL                     |
| T06-02 | حذف قيد شرطي                          | FAIL أو INDETERMINATE    |
| T06-03 | حذف استثناء                           | FAIL أو INDETERMINATE    |
| T06-04 | تحويل احتمال إلى يقين                 | FAIL                     |
| T06-05 | تغيير المجال                          | INDETERMINATE دون اشتقاق |
| T06-06 | عكس النفي                             | FAIL                     |
| T06-07 | مصدر صحيح، لكن لا يستلزم الجملة       | FAIL                     |
| T06-08 | إسناد الجملة إلى مصدر مجهول           | FAIL                     |
| T06-09 | إعادة صياغة أمينة                     | PASS                     |
| T06-10 | استنتاج صحيح مع اشتقاق مسجل           | PASS                     |
| T06-11 | مصدران مستقلان شكليًا لكنهما متعارضان | لا دمج تلقائي            |
| T06-12 | جملة تلخص مصدرًا دون توسيع دلالته     | PASS                     |

### 7\. مشكلة يجب ألا نخفيها: الاستلزام ليس إعادة صياغة

هناك فرق بين:

* Paraphrase: إعادة التعبير عن ادعاء دون تغيير معناه.

* Entailment: ادعاء جديد يلزم منطقيًا من ادعاء أو مجموعة ادعاءات.

* Inference: انتقال من مقدمات إلى نتيجة وفق قاعدة استدلال معلنة.

* Synthesis: بناء ادعاء مركب من مصادر متعددة.

هذه العمليات لا ينبغي أن تشترك في مدقّق واحد مبهم.

أقترح تمثيلها صراحة:

```ts
type DerivationKind =
  | "paraphrase"
  | "logical_entailment"
  | "formal_inference"
  | "empirical_synthesis";

interface Derivation {
  derivation_id: string;
  kind: DerivationKind;

  input_claims: string[];
  output_claim: string;

  rule_id?: string;
  rule_version?: string;

  checker_id?: string;
  checker_version?: string;

  result:
    | "verified"
    | "failed"
    | "not_checked"
    | "unsupported";
}
```

لا يجوز أن يكون `verified` مجرد وصف يكتبه النموذج المنشئ. يجب أن ينتج عن مدقّق محدد، مع إصدار وقواعد معروفة.

### 8\. مشكلة الاستقلال في الإسناد

يجب ألا نخلط بين:

* مصدرين مختلفين.

* مصدرين مستقلين في سلسلة النسب.

* مصدرين مستقلين في الأدلة التي اعتمدا عليها.

* نموذجين مختلفين أنتجا الادعاء نفسه.

مثال: مصدران صحفيان مختلفان ينقلان عن بيان رسمي واحد. هما مصدران منشوران، لكنهما ليسا بالضرورة شاهدين مستقلين على الواقعة.

لذلك نحتاج في T06 إلى فصل:

```ts
interface AttributionLineage {
  claim_id: string;
  source_id: string;
  source_lineage_id?: string;

  derivation_id?: string;

  independence:
    | "independent"
    | "shared"
    | "unknown";
}
```

`unknown` لا يُحتسب استقلالًا. وهذا لا يعني أن المصدر كاذب، بل يعني أن استقلاله لم يُثبت.

### 9\. معيار نجاح T06

لا نريد نظامًا يرفض كل شيء، ولا نظامًا يقبل كل شيء إذا وُجد CID.

لذلك نحتاج ضوابط متعاكسة:

Positive control — كشف التوسيع

`EXISTS → FORALL`

MUST FAIL

Negative control — قبول الأمانة

`EXISTS → EXISTS`

MUST PASS

Fail-closed control — نقص القدرة

`Unknown derivation`

INDETERMINATE

ويجب قياس:

* `false_acceptance_rate`: نسبة التوسعات الدلالية التي مرّت.

* `false_rejection_rate`: نسبة إعادة الصياغة الأمينة التي رُفضت.

* `unsupported_derivation_rate`: نسبة الاشتقاقات التي لا يستطيع المدقّق التعامل معها.

* `attribution_coverage`: نسبة الجمل المعرفية المرتبطة بسجلات مصدر.

* `lineage_completeness`: نسبة الأدلة التي لها سلسلة نسب معروفة.

لا نضع عتبة رقمية لهذه المقاييس قبل بناء مجموعة بيانات اختبار ذات حالات معلومة النتائج.

### 10\. حدود T06 الأولى

هذه النواة لا تثبت:

* أن تحليل اللغة الطبيعية صحيح.

* أن النموذج استخرج الكمّ من النص الأصلي بدقة.

* أن المصدر نفسه موثوق.

* أن الاستدلالات المركبة صحيح.

* أن مصدرين مستقلان معرفيًا لمجرد اختلاف هويتيهما.

إنها تثبت شيئًا أضيق: أن التمثيل الدلالي المهيكل لا يسمح بتمرير علاقة كمية غير مستلزمة في الحالة المختبرة.

وهذا هو المستوى الصحيح للبدء.

### 11\. بوابة المشروع بعد T06

| المكوّن                       | الحالة                                                            |
| ----------------------------- | ----------------------------------------------------------------- |
| T04 objection admissibility   | REFERENCE-TESTED                                                  |
| T04 multi-endorser withdrawal | REFERENCE-TESTED                                                  |
| T04c scheduler fairness       | REFERENCE-TESTED — author-reported                                |
| Sybil resistance              | OUT OF SCOPE — impossibility under unrestricted identity creation |
| T06 quantifier preservation   | PROPOSED — NOT RUN                                                |
| T06 source attribution        | PROPOSED                                                          |
| T06 derivation integrity      | OPEN                                                              |
| T05 evidence independence     | OPEN                                                              |
| Deterministic projection      | OPEN                                                              |
| JSON Schema / TLA+            | DEFERRED                                                          |

القرار المعماري الذي أريد تثبيته هنا:

لا تنتج MMDP «ملخصًا موثوقًا» لمجرد أن كل جملة تحمل مرجعًا. تنتج سجلًا من الادعاءات والاشتقاقات، ثم تسمح بإنشاء عرض نثري لا تتجاوز أي جملة فيه ما تسمح به علاقات الإسناد والاستلزام.

والقاعدة الجديدة لمراجعة MMDP:

> كل مدقّق يجب أن يُختبر بحالة إيجابية تكشف تعطيله، وحالة سلبية تثبت أنه لا يرفض كل شيء، وحالة حدودية تكشف ما لا يستطيع إثباته.

الخطوة التالية المنطقية: توسيع T06 من اختبار الكمّ إلى اختبار القيود والاستثناءات والنفي والاحتمال، ثم بناء مجموعة fixtures مرجعية قبل الانتقال إلى T05.
