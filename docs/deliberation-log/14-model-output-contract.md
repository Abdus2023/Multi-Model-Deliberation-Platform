أختار صياغة عقد مخرَج النموذج أولًا، ثم إعادة استنساخ التنفيذ واختباره. السبب: أصبح لدينا الآن تغييران بنيويان في دلالة الادعاء (`epistemic_operator` و`relation_kind`)، وتغيير في سلطة البيانات (`completion_status` مشتق لا مُعلَن). لا ينبغي تشغيل النماذج على عقد لم يُجمّد بعد؛ وإلا سنقيس مخرجات غير متجانسة، ثم نخلط أخطاء الاستخراج بأخطاء تصميم المخطط.

هناك نقطة مهمة في اقتراحك: تشغيل النماذج الستة عشر يجب أن يقيس الاستخراج الفعلي، لا أن يطلب من النموذج مقارنة نفسه بالذهبي أو تقييم أمانته. الذهبي يبقى مخفيًا عن النموذج، وتُجرى المقارنة خارجيًا بعد تثبيت المخرجات.

### 1\. قرارات العقد التي ينبغي تثبيتها

* `epistemic_operator` مستقل عن `polarity` و`modality`.

* `relation_kind` حقل دلالي مضبوط، لا نص حر.

* `completion_status` ليس جزءًا من مخرجات النموذج؛ يُشتق من تغطية المصدر والادعاءات الذهبية في التقييم.

* `quantifier: "none"` يُحذف إذا كان النفي ممثلًا في `polarity`؛ لا نسمح بترميزين متكافئين.

* الاقتباس مرتبط بمصدر مثبت على NFC عند الإدخال، مع إزاحات UTF-16، ومن دون تطبيع لاحق.

* الاختلافات بين تمثيلات العرض العربية لا تُدمج بصمت.

* `abstention` حدث استخراج له موضع وسبب، وليس ادعاءً فارغًا يُحتسب نجاحًا تلقائيًا.

### 2\. T06b.2 — عقد مخرَج النموذج المقترح

هذا عقد استخراج، وليس عقد تقييم أو تحكيم. النموذج يصف ما استخرجه من المصدر؛ ولا يقرر أن استخراجه صحيح أو مكتمل.

### 2.1 TypeScript contract

```ts
type Polarity = "positive" | "negative";

type Quantifier =
  | "exists"
  | "forall"
  | "count"
  | "unspecified";

type Modality =
  | "possible"
  | "probable"
  | "certain"
  | "unspecified";

type EpistemicOperator =
  | "asserted"
  | "not_established"
  | "unspecified";

type RelationKind =
  | "association"
  | "causal"
  | "temporal"
  | "unspecified";

interface SourceSpan {
  // UTF-16 code-unit offsets; end is exclusive.
  start: number;
  end: number;
  quote: string;
}

interface QualifiedText {
  text: string;
  evidence_spans: SourceSpan[];
}

interface ExtractedClaim {
  local_id: string;

  proposition: {
    subject: string;
    predicate: string;
    object?: string;

    quantifier: Quantifier;
    polarity: Polarity;
    modality: Modality;
    epistemic_operator: EpistemicOperator;
    relation_kind: RelationKind;
  };

  domain?: QualifiedText;
  conditions: QualifiedText[];
  exceptions: QualifiedText[];

  evidence_spans: SourceSpan[];
}

interface ExtractionAbstention {
  source_spans: SourceSpan[];
  reason_code:
    | "ambiguous_scope"
    | "ambiguous_reference"
    | "unparseable_relation"
    | "insufficient_context"
    | "other";
  explanation?: string;
}

interface ModelExtractionOutput {
  schema_version: "T06B-EXTRACTION-1";
  claims: ExtractedClaim[];
  abstentions: ExtractionAbstention[];
}
```

ما لا يوجد في العقد عمدًا:

* `completion_status`

* `is_complete`

* `confidence: number`

* `is_correct`

* `accepted`

* `verified`

* `consensus`

* `final_answer`

هذه كلها إما أحكام مشتقة من خارج النموذج، أو معلومات لا يجوز للنموذج أن يمنحها لنفسه بمجرد إصدارها.

### 2.2 الدلالة الملزمة للحقول الجديدة

| الحقل              | المعنى                                | مثال                        |
| ------------------ | ------------------------------------- | --------------------------- |
| polarity           | اتجاه إسناد المحمول                   | X حدث / X لم يحدث           |
| modality           | درجة الإمكان أو الجزم في صياغة المصدر | قد يحدث / ربما / يحدث قطعًا |
| epistemic_operator | موقف المصدر من ثبوت القضية            | يقرر P / لم يثبت P          |
| relation_kind      | طبيعة العلاقة بين أطراف القضية        | ارتباط / سببية / تعاقب زمني |

هناك فرق حاسم:

* `polarity = negative` يعني أن المصدر ينفي القضية .

* `epistemic_operator = not_established` يعني أن المصدر لا يقرر ثبوت ، ولا يقرر بالضرورة نفيها.

إذًا:

```text
"X is not the cause"
  polarity = negative
  epistemic_operator = asserted

"It has not been established that X is the cause"
  polarity = positive
  epistemic_operator = not_established
```

هذا الترميز يفترض أن القضية الأساسية هي «X سبب». أما صياغة المصدر الفعلية فتُحفظ في `evidence_spans`.

وأقترح استعمال `unspecified` بدل `unknown` في الحقول الدلالية: الأول يعني أن المصدر لا يحدد القيمة، والثاني قد يُفهم خطأً على أنه عدم يقين النموذج. عدم قدرة النموذج على الاستخراج تمثلها `abstentions`، لا قيمة دلالية داخل الادعاء.

### 2.3 قاعدة منع الترميز المزدوج

`none` غير مسموح به في `quantifier`.

مثال «لم تفشل أي حالة»:

```json
{
  "quantifier": "forall",
  "polarity": "negative"
}
```

لا نقبل:

```json
{
  "quantifier": "none",
  "polarity": "negative"
}
```

لأن هذا يفتح باب تمثيلين لنفس المعنى، ثم خلافات محاذاة مصطنعة. يجب أن يرفض المدقق أي قيمة خارج مجموعة `Quantifier` المحددة، لا أن يحاول تخمين قصد النموذج.

### 3\. عقد المصدر والإزاحات — T06b.1

### 3.1 هوية المصدر

أقترح فصل هوية المحتوى عن سجل الاستقبال:

```ts
interface SourceArtifact {
  source_id: string;
  content_hash: string;       // SHA-256 of pinned NFC UTF-8 bytes
  hash_algorithm: "sha256";
  normalization: "NFC";
  offset_unit: "utf16_code_units";
  text: string;
}
```

قواعد التنفيذ:

* يُستقبل النص الأصلي، ويُطبّق NFC مرة واحدة عند إنشاء `SourceArtifact`.

* تُحسب البصمة على بايتات UTF-8 للنص بعد NFC.

* تُستخدم هذه النسخة المثبتة وحدها في الاستخراج والإزاحات والاقتباسات.

* لا يُطبّق NFC أو NFKC أو حذف محارف اتجاه أو أي تحويل آخر بعد تثبيت المصدر.

* إذا أُعيد استقبال نص ذي أشكال عرض مختلفة، يُنشأ له مصدر مستقل وبصمة مستقلة؛ لا ندمجه بصمت.

* إذا كان الاحتفاظ بالمدخل الأصلي مهمًا للتدقيق، يُحفظ منفصلًا كبايتات استقبال مع بصمته، لا باعتباره النص المرجعي للاقتباسات.

هذا يحل التناقض بين التطبيع والاقتباس: الاقتباس حرفي بالنسبة إلى التمثيل المثبت، لا بالضرورة إلى بايتات الإدخال قبل NFC.

### 3.2 سياسة محارف `Cf`

أوصي في الإصدار الأول بسياسة preserve-and-diagnose:

* الاحتفاظ بمحارف `Cf` كما هي داخل المصدر.

* عدم حذفها من الاقتباس تلقائيًا.

* عدم إجراء مطابقة تقريبية تتجاهلها.

* عند فشل المطابقة، إظهار المحارف المخفية وقيم Unicode ومواضعها.

* تسجيل وجودها في تشخيص المصدر.

مثال تشخيصي:

```text
SPAN_MISMATCH

Expected quote:
  "بعض الحالات لم تفشل"

Source segment:
  "بعض الحالات‏ لم تفشل"

Unexpected code point:
  U+200F RIGHT-TO-LEFT MARK

Source UTF-16 range:
  [0, 21)
```

بهذا لا يتحول اختلاف غير مرئي إلى `false` بلا تفسير. وإذا أردنا لاحقًا سياسة إزالة أو تحويل لمحارف بعينها، فهذا تغيير إصدار في عقد المصدر، لا إصلاح صامت داخل المدقق.

### 3.3 شروط قبول الاقتباس

يجب أن ينجح الاقتباس في جميع الشروط التالية:

* `start` و`end` عددان صحيحان.

* `0 <= start < end <= source.text.length`.

* `quote === source.text.slice(start, end)`.

* يحتوي الاقتباس على محرف واحد على الأقل ليس White_Space ولا Control ولا Format ولا Punctuation.

* لا يُسمح باقتباس مسافة أو علامة ترقيم وحدها باعتباره سندًا لادعاء.

الشرط الأخير لا يثبت أن الاقتباس يدعم الادعاء دلاليًا؛ بل يستبعد سندًا فارغ المحتوى فقط.

اختبار non-BMP إلزامي، لا اختياري:

```ts
const source = "🔬 بعض الحالات فشلت";

// Offsets are UTF-16 code units.
const start = 3;
const end = 19;

const quote = source.slice(start, end);

assert(quote === "بعض الحالات فشلت");
assert(validateSpan(source, { start, end, quote }).valid);
```

ويجب إضافة اختبار معاكس يمرر إزاحات code points `(2, 18)` إلى مدقق UTF-16، ويتوقع الرفض. لا يكفي اختبار أن الاقتباس العربي يبدو صحيحًا؛ يجب اختبار أن المدقق يرفض الاصطلاح الخطأ.

### 4\. بيانات التشغيل التي يملكها المنسّق، لا النموذج

لا ينبغي أن يُسمح للنموذج بتحديد هويته أو إصدار تقييم لمدى استقلاله. يضيف المنسّق سجل التشغيل بعد استلام المخرجات:

```ts
interface ExtractionRunRecord {
  extraction_id: string;
  source_hash: string;

  provider_id: string;
  model_id: string;
  model_version: string;

  prompt_version: string;
  schema_version: string;

  started_seq: number;
  completed_seq?: number;

  exposure_group: string;
  prior_independence: "unknown";
  session_independence:
    | "independent"
    | "shared"
    | "unknown";

  output_hash?: string;
  execution_status:
    | "completed"
    | "failed"
    | "timed_out"
    | "invalid_output";
}
```

`exposure_group` وسجل التعرض يحددان ما إذا كان النموذج قد اطلع على مخرجات النماذج الأخرى. لا يكفي اختلاف أسماء النماذج أو مزودي الخدمة لإثبات الاستقلال.

التجربة الأساسية يجب أن تعمل بهذا الترتيب:

1\. تثبيت المصدر والمرجع الذهبي

مصدر NFC واحد، بصمة ثابتة، ومرجع ذهبي محفوظ خارج بيئة النماذج.

2\. استخراج مستقل

كل نموذج يتلقى المصدر والتعليمات والمخطط نفسه، دون رؤية مخرجات الآخرين أو المرجع الذهبي.

3\. تحقق آلي

JSON/schema، الإزاحات، الاقتباسات، الحقول المطلوبة، وعدم وجود حقول محظورة.

4\. مقارنة خارجية بالذهبي

قياس صحة الادعاءات والقيود والحذف والإضافات، لا تقييم النموذج لنفسه.

5\. تقرير الاختبار

نتائج كل نموذج منفردًا، ثم الأخطاء المشتركة والاختلافات، مع إبقاء الحالات غير المحسومة ظاهرة.

### 5\. ما الذي نقيسه في التشغيل الفعلي؟

يجب ألا نختزل النتيجة في رقم اتفاق واحد.

| المقياس                   | السؤال الذي يجيب عنه                               |
| ------------------------- | -------------------------------------------------- |
| Schema validity           | هل احترم النموذج العقد؟                            |
| Span validity             | هل الاقتباسات موجودة فعلًا في المصدر؟              |
| Semantic fidelity         | هل حافظ على معنى النص؟                             |
| Qualifier accuracy        | هل حفظ النفي والكمّ والشرط والاستثناء والسببية؟    |
| Claim precision           | كم من الادعاءات المستخرجة صحيح بالنسبة إلى الذهبي؟ |
| Claim recall              | كم من الادعاءات الذهبية استُخرج؟                   |
| Omission rate             | كم ادعاءً أغفله النموذج؟                           |
| Unsupported addition rate | كم ادعاءً أضافه دون سند؟                           |
| Abstention rate           | كم مرة امتنع عن الاستخراج؟                         |
| Pairwise agreement        | إلى أي مدى تتفق النماذج في الاستخراج؟              |
| Shared error rate         | ما نسبة الأخطاء التي ارتكبتها النماذج معًا؟        |

هناك قيد مهم: لا يمكن حساب `shared_error_rate` بمجرد وجود مخرجات متطابقة. يجب أولًا تحديد الأخطاء مقابل المرجع الذهبي، ثم مقارنة الأخطاء بين النماذج.

كما أن محاذاة الادعاءات نفسها لم تُحسم بعد في T06b.3. لذلك أقترح أن تكون أول تجربة على مجموعة صغيرة من الحالات ذات محاذاة ذهبية محددة يدويًا، بما فيها B15، بدل بناء محاذاة آلية جديدة بالتزامن مع التجربة.

### 6\. بوابة الاختبار قبل استدعاء النماذج

هذه مجموعة الضوابط التي ينبغي أن تفشل إذا كان التنفيذ معطّلًا أو متساهلًا:

| الاختبار                      | السلوك المطلوب                                           | طبيعة الضابط |
| ----------------------------- | -------------------------------------------------------- | ------------ |
| NFC identity                  | اختلاف النص بعد NFC ينتج هوية مختلفة                     | Positive     |
| Non-BMP offsets               | رفض إزاحات code points                                   | Negative     |
| Exact quote                   | رفض اقتباس لا يطابق المقطع                               | Negative     |
| Empty-content quote           | رفض المسافات والترقيم وحدهما                             | Negative     |
| Hidden Cf                     | رفض المطابقة غير الحرفية مع تشخيص Unicode                | Negative     |
| not_established               | كشف تحويل غياب الإثبات إلى نفي                           | Positive     |
| association → causal          | كشف تقوية العلاقة                                        | Positive     |
| Empty claims                  | لا يُحتسب استخراج فارغ نجاحًا                            | Positive     |
| Missing claim                 | كشف إسقاط أحد ادعاءين ذهبيين                             | Positive     |
| Abstention                    | قبول الامتناع المبرر بوصفه امتناعًا، لا استخراجًا صحيحًا | Positive     |
| completion_status             | رفض الحقل إذا أصدره النموذج                              | Negative     |
| Duplicate quantifier encoding | رفض quantifier: none                                     | Negative     |

الضابط الإيجابي هنا مهم: يجب أن نثبت أن المميّز يستطيع اكتشاف الخطأ فعلًا، لا أن نثبت فقط أنه يرفض مدخلات غير صالحة.

### 7\. ترتيب التنفيذ والبوابة

| المرحلة       | العمل                                  | الحالة المقترحة                                                   |
| ------------- | -------------------------------------- | ----------------------------------------------------------------- |
| T06b.1        | NFC identity + UTF-16 + Cf diagnostics | REFERENCE-TESTED — author-reported، مع ضرورة تثبيت اختبارات العقد |
| T06b.2a       | تثبيت schema الجديد                    | PROPOSED                                                          |
| T06b.2b       | مدقق الحقول والاقتباسات                | PROPOSED                                                          |
| T06b.2c       | إعادة تشغيل B01–B16 على العقد الجديد   | NOT RUN                                                           |
| T06b.2d       | استخراج فعلي من نماذج مستقلة           | OPEN                                                              |
| T06b.2e       | مقارنة المخرجات بالذهبي                | OPEN                                                              |
| T06b.3        | المحاذاة واختلافات النماذج             | DEFERRED                                                          |
| T06b.4        | التحكيم البشري                         | PROPOSED                                                          |
| ρ calibration | معايرة تجريبية                         | DEFERRED                                                          |

قرار البوابة: لا ننتقل إلى محرك الاتفاق أو المحاذاة العامة قبل نجاح الاختبارات التعاقدية وإجراء استخراج فعلي.

وأضيف قيدًا منهجيًا: نتائج B01–B16 الحالية لا تثبت أن العقد الجديد صحيح لغويًا بصورة عامة. هي تثبت، وفق تقريرك، أن المميّز كشف الاضطرابات المصطنعة التي صُمم لاكتشافها. المرجع الذهبي نفسه يحتاج مراجعة مستقلة، خصوصًا في الحالات العربية الملتبسة.

الخطوة التنفيذية التالية: أرسل ملف T06b الكامل الذي نفّذت عليه الاختبارات. سأعيد فحص التنفيذ نفسه، وأقارن كل حقل في الكود بالعقد أعلاه، وأحدد الاختبارات الناقصة والتناقضات قبل أن نستهلك استدعاءات النماذج. لا أريد أن نعلن نجاح العقد اعتمادًا على جدول نتائج لا يختبر كل خصائصه.
