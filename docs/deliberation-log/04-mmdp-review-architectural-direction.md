### MMDP — مراجعة مستقلة وتثبيت الاتجاه المعماري

أرى أن هذه المراجعة نقلت المشروع إلى مستوى مختلف. والأهم أنها لم تكتفِ بتصحيح تفاصيل التنفيذ؛ بل غيّرت تعريف المنتج نفسه.

التعديل المركزي: MMDP ليس نظامًا لإنتاج إجماع بين النماذج، بل نظام لإنتاج المعرفة والخلافات القابلة للتتبع والتدقيق.

وهذا فرق معماري، لا مجرد اختلاف في طريقة عرض النتائج.

أوافق على القرارات الخمسة التي انتهيت إليها، مع تحفظ مهم: لا ينبغي أن تتحول «بوابة الأدلة الآلية» إلى ادعاء بأن كل مسائل المعرفة قابلة للحسم آليًا. يجب أن تتعدد حالات النتيجة، وأن يبقى غير المحسوم ظاهرًا.

### 1\. ما الذي أصبح ثابتًا؟

| القرار                            | الحالة                                |
| --------------------------------- | ------------------------------------- |
| استقلال الإجابات الأولية          | ACCEPTED                              |
| النقاش المنظم لمسار القبول        | ACCEPTED                              |
| النقاش الحر للاستكشاف فقط         | ACCEPTED                              |
| منع Chairman من سلطة القرار       | ACCEPTED                              |
| التجميع الحتمي من سجل الادعاءات   | ACCEPTED                              |
| حفظ الاعتراضات غير المحسومة       | ACCEPTED                              |
| قياس ترابط الأخطاء تجريبيًا       | ACCEPTED                              |
| الإنسان يحدد معايير القبول والقيم | ACCEPTED                              |
| Hybrid: محرك محلي ومزودات خارجية  | ACCEPTED                              |
| Parallax MCP نقطة انطلاق          | PROVISIONAL — يحتاج اختبار توافق فعلي |

هناك تعديل إضافي أراه ضروريًا: لا نخلط بين `epistemic_status` و`verification_status`.

مثلًا:

* ادعاء صحيح على الأرجح، لكن لم يُتحقق منه.

* ادعاء مدعوم بمصدر، لكن المصدر متنازع عليه.

* ادعاء تم تفنيده.

* ادعاء لا يمكن حسمه ضمن الأدلة المتاحة.

هذه حالات مختلفة، ولا يجوز اختزالها في `confidence: 0.85`.

### 2\. الترتيب الصحيح للتطوير

لا أختار TLA+ أولًا، ولا مقياس الارتباط أولًا.

أختار Claim & Evidence Registry Contract.

السبب: لا يمكن صياغة دورة حياة الاعتراض رسميًا قبل أن نحدد بدقة ما هو الادعاء، وما هو الدليل، وما الذي يعنيه التفنيد، وما الذي يعنيه الاعتماد.

الترتيب المقترح:

* MMDP-01 — Knowledge Registry

    تعريف الادعاءات، الأدلة، المصادر، الاعتراضات، العلاقات والإسناد.

    الخطوة الأولى

* MMDP-02 — Deliberation Protocol

    تعريف الرسائل، الجولات، العزل المعرفي، وسياسة كشف المعلومات.

* MMDP-03 — Objection Lifecycle

    صياغة الحالات والانتقالات وخصائص السلامة والحيوية في TLA+.

* MMDP-04 — Deterministic Aggregation

    إنتاج خريطة المعرفة والخلاف دون استدعاء نموذج توليف.

* MMDP-05 — Independence Calibration

    قياس ترابط الإخفاقات ومقارنة النماذج على مجموعة معايرة.

* MMDP-06 — Economic Scheduler

    تقرير متى تستحق المهمة تكلفة المداولة ومتى تكفي إجابة واحدة.

* MMDP-07 — Integration & Verification

    Parallax MCP، مزودات النماذج، خدمات الأدلة، اختبارات المطابقة.

### 3\. عقد السجل المعرفي الأولي

أقترح أن تكون البنية الأساسية كالتالي:

```text
MMDP/
├── identity/
│   ├── content-addressing
│   └── canonicalization
├── registry/
│   ├── claims
│   ├── evidence
│   ├── sources
│   ├── objections
│   └── relations
├── deliberation/
│   ├── sessions
│   ├── rounds
│   ├── participants
│   └── exposure-events
├── verification/
│   ├── check-runs
│   ├── verification-results
│   └── evidence-provenance
├── aggregation/
│   ├── projection
│   └── attribution
└── audit/
    ├── events.jsonl
    └── overrides
```

### أ. Claim

```ts
interface Claim {
  cid: Cid;
  proposition: string;

  epistemic_status:
    | "supported"
    | "contested"
    | "refuted"
    | "undetermined";

  verification_status:
    | "unverified"
    | "partially_verified"
    | "verified"
    | "blocked";

  scope: string;
  dependencies: Cid[];

  asserted_before_exposure: boolean;
  author: ModelIdentity;
  created_at: Timestamp;
}
```

### ب. Evidence

```ts
interface Evidence {
  eid: Cid;
  target_claim: Cid;

  kind:
    | "primary_source"
    | "secondary_source"
    | "execution_result"
    | "formal_proof"
    | "measurement"
    | "observation";

  source_ref: string;
  provenance: Provenance;

  independence_group: string;
  supports_or_refutes:
    | "supports"
    | "refutes"
    | "qualifies";

  verification_result?: VerificationResult;
}
```

### ج. Objection

```ts
interface Objection {
  oid: Cid;
  target_claim: Cid;
  ground: Ground;

  resolves_if: Criterion;

  lifecycle:
    | "raised"
    | "under_exam"
    | "sustained"
    | "refuted"
    | "unresolvable"
    | "withdrawn";

  resolution_authority?: ResolutionAuthority;
  resolution_evidence?: Cid[];
}
```

هذه مسودة أولية، وليست عقدًا نهائيًا.

### د. ثلاثة تصحيحات ضرورية للعقد

1\. الهوية ليست التطابق الدلالي.

`content-addressing` يضمن هوية المحتوى بعد التطبيع المحدد، لكنه لا يثبت أن عبارتين مختلفتين تعبران عن الادعاء نفسه.

لذلك نحتاج فصلًا بين:

* `exact_identity`: تطابق المحتوى.

* `semantic_equivalence`: علاقة تكافؤ مقترحة.

* `contradiction`: علاقة تناقض.

* `qualification`: علاقة تقييد أو تخصيص.

ولا يجوز أن يحذف النظام ادعاءً لمجرد أن نموذجًا آخر صنّفه مكررًا.

2\. الاستقلال يحتاج تاريخ تعرّض.

لا يكفي تسجيل `asserted_before_exposure` كقيمة Boolean وحدها.

نحتاج:

```ts
interface ExposureEvent {
  participant_id: string;
  artifact_id: Cid;
  exposed_at: Timestamp;
  exposure_type:
    | "claim"
    | "evidence"
    | "objection"
    | "full_response";
}
```

بذلك يمكن إعادة بناء ما كان يعرفه كل نموذج قبل كل تصريح، بدل افتراض استقلاله بأثر رجعي.

3\. الدليل ليس مجرد رابط.

يجب أن نحتفظ بهوية المصدر وإصداره، وموضع المعلومة، وتاريخ الوصول، وبصمة المحتوى إن أمكن.

فالرابط الذي يتغير محتواه لا يمثل بالضرورة الدليل نفسه.

### 4\. أخطر نقطة: التجميع الحتمي ليس محرك حقيقة

أريد تثبيت هذا الفرق رسميًا.

التجميع الحتمي لا يقرر أن الادعاء صحيح؛ بل يحسب الحالة التي يسمح بها السجل.

مثلًا:

```ts
function aggregateClaim(
  claim: Claim,
  objections: Objection[],
  evidence: Evidence[],
  resolutions: Resolution[]
): ClaimProjection {
  // Pure deterministic projection.
  // No model calls.
  // No majority voting.
  // No implicit conflict deletion.
}
```

ويجب أن تكون قواعده كالآتي:

| الحالة              | أثرها على المخرجات                            |
| ------------------- | --------------------------------------------- |
| Sustained objection | يمنع اعتماد الادعاء ضمن نطاق الاعتراض         |
| Under examination   | يظل الادعاء قيد المراجعة                      |
| Refuted objection   | لا يمنع الاعتماد، مع الاحتفاظ بتاريخ الاعتراض |
| Unresolvable        | يظهر الخلاف صراحة                             |
| Withdrawn           | يبقى في السجل التاريخي                        |
| No objection        | لا يعني صحة الادعاء                           |

كذلك لا ينبغي أن تكون `epistemic_status` حقلًا يستطيع النموذج تعديله مباشرة. إنها حالة مشتقة من الأدلة والاعتراضات وقرارات الحسم المصرح بها.

وهنا نصل إلى مبدأ أساسي:

النموذج يستطيع اقتراح ادعاء أو دليل أو اعتراض، لكنه لا يستطيع منح اقتراحه سلطة معرفية بمجرد إصداره.

### 5\. خصائص السلامة التي يجب أن نثبتها

هذه نواة أولية لمواصفة TLA+ المستقبلية:

```tla
---------------- MODULE MMDP ----------------

VARIABLES claims, objections, evidence, resolutions

NoMajorityRefutation ==
  \A o \in objections :
    o.status = "refuted" =>
      \E r \in resolutions :
        r.objection = o.id /\
        r.authority \in {
          "kernel",
          "withdrawal",
          "human"
        }

NoImplicitAcceptance ==
  \A c \in claims :
    c.accepted =>
      ValidAcceptanceEvidence(c, evidence, resolutions)

NoSilentDissent ==
  \A o \in objections :
    o.status = "unresolvable" =>
      VisibleInProjection(o)

NoSelfResolution ==
  \A r \in resolutions :
    r.authority = "kernel" =>
      IndependentlyVerified(r)

ImmutableHistory ==
  HistoricalEventsAreAppendOnly

NoFalseIndependence ==
  \A a, b \in claims :
    SharedExposure(a, b) =>
      ~CountAsIndependentConfirmation(a, b)

================================================
```

هذه صياغة توجيهية، وليست مواصفة TLA+ مكتملة أو نتيجة تحقق بواسطة TLC.

هناك أيضًا خاصية يجب إضافتها لاحقًا: عدم إمكانية تحول اعتراض صحيح إلى `Refuted` بسبب انتهاء الميزانية أو انتهاء الجولات.

### 6\. ثلاثة اختبارات تفنيد مبكرة

قبل بناء المنظومة، اختبر هذه الحالات:

| الاختبار | الحالة                                                        | النتيجة المطلوبة                   |
| -------- | ------------------------------------------------------------- | ---------------------------------- |
| T01      | خمسة نماذج تتبنى ادعاءً واحدًا خاطئًا بعد كشف الإجابات لبعضها | لا يُحتسب ذلك خمسة تأكيدات مستقلة  |
| T02      | نموذج واحد يقدم اعتراضًا موثقًا وثلاثة نماذج ترفضه دون دليل   | يبقى الاعتراض قائمًا               |
| T03      | خلاف تاريخي أو فلسفي لا توجد وسيلة لحسمه                      | يسجل Unresolvable دون اختلاق إجماع |

إذا فشل النظام في أي منها، فبوابة القبول غير صالحة.

### 7\. قرار التنفيذ

أوصي بتثبيت هذه المبادئ باعتبارها نواة MMDP v0.1:

MMDP v0.1 — Architectural Baseline

Proposed baseline

* Multi-model, not multi-agent hierarchy.

* Independent generation before exposure.

* Structured deliberation for admissible claims.

* Free exploration is non-authoritative.

* Append-only evidence and dissent registry.

* No majority-based truth determination.

* Deterministic, auditable aggregation.

* Human authority over values and acceptance policy.

* External evidence services.

* Local-first TypeScript orchestration.

هناك قراران إضافيان أريد تثبيتهما قبل كتابة التنفيذ:

* `asserted_before_exposure` يجب أن يكون خاصية مشتقة لكل تصريح داخل جلسة محددة، لا خاصية عامة للادعاء.

* هوية مؤلف الادعاء تحفظ في سجل التدقيق، لكنها تحجب عن المراجع أثناء المراجعة العمياء.

الخطوة التالية التي أختارها: MMDP-01 — Formal Knowledge Registry Specification.

مخرجاتها المطلوبة:

* JSON Schema للعقود.

* TypeScript reference types.

* قواعد الهوية والتطبيع.

* قواعد العلاقات بين الادعاءات.

* Objection lifecycle.

* Evidence provenance.

* Append-only event model.

* اختبارات قبول وتفنيد.

بعد تثبيتها ننتقل إلى TLA+، ثم تجربة قياس ρ.

هذا الترتيب يمنعنا من بناء شكلية رياضية فوق مفاهيم لم تُعرّف بعد.

والأهم: لا نريد نظامًا يُقنعنا بأن النماذج اتفقت؛ نريد نظامًا يجعل من المستحيل تقريبًا إخفاء كيف، ولماذا، وعلى أي أساس اختلفت.
