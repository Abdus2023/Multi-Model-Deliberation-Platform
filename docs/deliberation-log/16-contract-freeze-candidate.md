أتفق مع القرار: إعادة كتابة المميّز من الصفر فوق عقد مجمّد، لا ترقيع الملف التاريخي.

لكن تدقيقك يكشف مشكلة أعمق من العيوب الثمانية: لا يجوز أن يكون المميّز دالة واحدة تجمع التحقق البنيوي، والتحقق من المصدر، والمحاذاة، والحكم الدلالي. يجب فصل هذه السلطات، بحيث لا تستطيع نتيجة ناجحة في طبقة أن تتجاوز فشل طبقة أخرى.

وأضيف تصحيحًا إلى اقتراحي السابق: `SourceArtifact` و`ExtractionRunRecord` ليسا جزءًا من JSON الذي يصدره النموذج. إنهما سجلاّن يملأهما النظام المضيف. العقد التالي يحدد مخرجات النموذج فقط.

### T06b.2 — Contract Freeze Candidate

### 1\. نموذج السلطة

| الطبقة                  | مسؤوليتها                         | صاحب السلطة                             |
| ----------------------- | --------------------------------- | --------------------------------------- |
| A. Output schema        | شكل مخرجات الاستخراج              | JSON Schema                             |
| B. Source integrity     | هوية المصدر والإزاحات والاقتباسات | Host validator                          |
| C. Structural integrity | الحقول والقيم والعلاقات الداخلية  | Host validator                          |
| D. Gold alignment       | ربط ادعاءات المرشح بالمرجع        | Test harness / human                    |
| E. Semantic fidelity    | اكتشاف تحريف المعنى               | Deterministic comparator + adjudication |
| F. Completeness         | كشف الادعاءات المفقودة والإضافات  | Gold evaluator                          |
| G. Agreement            | مقارنة النماذج                    | Analysis layer                          |

لا يجوز لأي طبقة أن تصدر حكمًا يتجاوز صلاحيتها.

### 2\. JSON Schema — عقد مخرجات النموذج

أقترح JSON Schema Draft 2020-12، مع `additionalProperties: false` في جميع الكائنات، ورفض القيم غير المعروفة بدل محاولة إصلاحها.

```json

{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:mmdp:t06b:extraction:1",
  "title": "T06B-EXTRACTION-1",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "schema_version",
    "claims",
    "abstentions"
  ],
  "properties": {
    "schema_version": {
      "const": "T06B-EXTRACTION-1"
    },
    "claims": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/claim"
      }
    },
    "abstentions": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/abstention"
      }
    }
  },
  "$defs": {
    "span": {
      "type": "object",
      "additionalProperties": false,
      "required": ["start", "end", "quote"],
      "properties": {
        "start": {
          "type": "integer",
          "minimum": 0
        },
        "end": {
          "type": "integer",
          "minimum": 1
        },
        "quote": {
          "type": "string",
          "minLength": 1
        }
      }
    },
    "qualifiedText": {
      "type": "object",
      "additionalProperties": false,
      "required": ["text", "evidence_spans"],
      "properties": {
        "text": {
          "type": "string",
          "minLength": 1
        },
        "evidence_spans": {
          "type": "array",
          "minItems": 1,
          "items": {
            "$ref": "#/$defs/span"
          }
        }
      }
    },
    "claim": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "local_id",
        "proposition",
        "conditions",
        "exceptions",
        "evidence_spans"
      ],
      "properties": {
        "local_id": {
          "type": "string",
          "minLength": 1
        },
        "proposition": {
          "$ref": "#/$defs/proposition"
        },
        "domain": {
          "$ref": "#/$defs/qualifiedText"
        },
        "conditions": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/qualifiedText"
          }
        },
        "exceptions": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/qualifiedText"
          }
        },
        "evidence_spans": {
          "type": "array",
          "minItems": 1,
          "items": {
            "$ref": "#/$defs/span"
          }
        }
      }
    },
    "proposition": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "subject",
        "predicate",
        "quantifier",
        "polarity",
        "modality",
        "epistemic_operator",
        "relation_kind"
      ],
      "properties": {
        "subject": {
          "$ref": "#/$defs/qualifiedText"
        },
        "predicate": {
          "$ref": "#/$defs/qualifiedText"
        },
        "object": {
          "$ref": "#/$defs/qualifiedText"
        },
        "quantifier": {
          "enum": [
            "exists",
            "forall",
            "count",
            "unspecified"
          ]
        },
        "polarity": {
          "enum": [
            "positive",
            "negative"
          ]
        },
        "modality": {
          "enum": [
            "possible",
            "probable",
            "certain",
            "unspecified"
          ]
        },
        "epistemic_operator": {
          "enum": [
            "asserted",
            "not_established",
            "unspecified"
          ]
        },
        "relation_kind": {
          "enum": [
            "association",
            "causal",
            "temporal",
            "unspecified"
          ]
        }
      }
    },
    "abstention": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "source_spans",
        "reason_code"
      ],
      "properties": {
        "source_spans": {
          "type": "array",
          "minItems": 1,
          "items": {
            "$ref": "#/$defs/span"
          }
        },
        "reason_code": {
          "enum": [
            "ambiguous_scope",
            "ambiguous_reference",
            "unparseable_relation",
            "insufficient_context",
            "other"
          ]
        },
        "explanation": {
          "type": "string"
        }
      }
    }
  }
}
```

### ملاحظة تعاقدية

هذا المخطط يثبت الشكل والقيم المسموحة فقط. لا يثبت:

* أن `subject` مستخرج بصورة صحيحة.

* أن `relation_kind` يعكس النص.

* أن الاقتباس يدعم الادعاء.

* أن النموذج استخرج كل الادعاءات.

* أن الامتناع مبرر.

هذه مسؤوليات الطبقات التالية.

### 3\. مجموعة القيم المغلقة

| الحقل              | القيم المقبولة                             |
| ------------------ | ------------------------------------------ |
| quantifier         | exists, forall, count, unspecified         |
| polarity           | positive, negative                         |
| modality           | possible, probable, certain, unspecified   |
| epistemic_operator | asserted, not_established, unspecified     |
| relation_kind      | association, causal, temporal, unspecified |
| reason_code        | القيم الخمس المحددة في المخطط              |

رفض صريح:

* `none`

* `unknown`

* `completion_status`

* `is_complete`

* `confidence`

* `is_correct`

* `verified`

* `accepted`

لا توجد عملية تحويل تلقائية من `unknown` إلى `unspecified`. يجب رفض القيمة غير المتعاقد عليها وتسجيل `invalid_output`.

### 4\. مشكلات دلالية لا يغلقها هذا العقد وحده

هناك ثلاث مسائل ينبغي عدم إخفائها تحت عبارة «المخطط مجمّد».

أ. `epistemic_operator` يحتاج مراجعة دلالية.

التمييز بين:

* `asserted`

* `not_established`

* `unspecified`

مفيد، لكنه لا يمثل كل المواقف المعرفية الممكنة، مثل `disputed` أو `reported` أو `denied_by_source`.

لا أضيف هذه القيم الآن؛ بل أسجلها كـ `OPEN` حتى لا يتضخم المخطط قبل اختبار الحاجة الفعلية.

ب. `relation_kind` ليس سلّمًا عدديًا عامًا.

لا يجوز افتراض أن:

```text
unspecified < association < temporal < causal
```

فالزمن والارتباط ليسا درجتين في محور واحد. المقارنة بين `association` و`causal` يجب أن تكون قاعدة نوعية محددة، لا مقارنة أعداد.

ج. `conditions` و`exceptions` ليستا مجموعتين نصيتين.

يجب أن يبقى كل عنصر مربوطًا بموضع مصدره. لكن وجود الاقتباس لا يكفي لإثبات أن الشرط أو الاستثناء مرتبط بالادعاء الصحيح. هذه مسألة semantic attachment تحتاج اختبارات منفصلة.

### 5\. بروتوكول إعادة كتابة المميّز

أقترح ألا تكون `verdict(golds, candidates)` هي الواجهة الرئيسية. نحتاج مراحل صريحة:

```text
parse_output
    |
    v
validate_schema
    |
    v
validate_source_identity
    |
    v
validate_all_spans
    |
    v
validate_structural_invariants
    |
    v
align_against_gold
    |
    v
compare_semantics
    |
    v
evaluate_completeness
    |
    v
emit_evaluation_record
```

أي فشل في مرحلة يمنع إعلان النجاح النهائي، مع الاحتفاظ بنتائج المراحل السابقة لأغراض التشخيص.

### عقد المحاذاة

لا تستخدم `zip`، ولا ترتيب المصفوفة، ولا تشابه النص وحده.

```ts
interface GoldAlignment {
  gold_claim_id: string;
  candidate_local_id: string | null;
  alignment_status:
    | "matched"
    | "missing"
    | "ambiguous"
    | "split"
    | "merged";
  reviewed_by: "fixture_author" | "independent_reviewer";
}
```

في أول مجموعة اختبارات، تكون المحاذاة مُصرّحًا بها في بيانات الاختبار. لا نسمح للمميّز بأن يختار محاذاة تُحسّن نتيجته.

أما `split` و`merged` فيظلان حالتين ظاهرتين؛ لا نختزل ادعاءين في ادعاء واحد لمجرد تشابه المحتوى.

### 6\. اختبارات مضادة إلزامية

أوافق على اعتماد اختبار المخرب `saboteur` لكل ضابط. لكن ينبغي صياغة الاختبار بصورة أقوى:

| الحالة              | التنفيذ الطبيعي      | تنفيذ مخرب                  | المتوقع     |
| ------------------- | -------------------- | --------------------------- | ----------- |
| اختلاف القطبية      | violation            | diff معطّل                  | يفشل الضابط |
| تقوية السببية       | violation            | relation check معطّل        | يفشل الضابط |
| حذف ادعاء أول       | completeness failure | completeness معطّل          | يفشل الضابط |
| إضافة ادعاء         | unsupported addition | addition check معطّل        | يفشل الضابط |
| اقتباس مزور         | span failure         | span validator معطّل        | يفشل الضابط |
| قيمة enum غير صالحة | schema failure       | enum validation معطّل       | يفشل الضابط |
| حقل محظور           | output failure       | forbidden-field check معطّل | يفشل الضابط |
| امتناع بلا موضع     | abstention failure   | abstention validation معطّل | يفشل الضابط |

المعيار ليس أن المخرب يمر دائمًا أو يفشل دائمًا؛ بل أن كل ضابط يثبت أنه يكتشف تحديدًا العطب الذي صُمم لاكتشافه.

### 7\. حالة المشروع بعد هذا التسليم

| البند                        | الحالة                          |
| ---------------------------- | ------------------------------- |
| الملف التاريخي 158 سطرًا     | REPRODUCIBLE — RC=0 حسب تقريرك  |
| المميّز التاريخي             | PARTIAL — غير صالح كتنفيذ للعقد |
| JSON Schema أعلاه            | PROPOSED                        |
| القيم المغلقة                | PROPOSED                        |
| Source integrity integration | NOT IMPLEMENTED                 |
| Gold alignment               | NOT IMPLEMENTED                 |
| Semantic comparator الجديد   | NOT IMPLEMENTED                 |
| Saboteur suite               | REQUIRED — NOT IMPLEMENTED      |
| Actual model extraction      | BLOCKED BY CONTRACT FREEZE      |

قرار مهم: لا أعتبر العقد أعلاه `FROZEN` بعد. يجب أن يُراجع خصوصًا تمثيل النفي المعرفي، والارتباط السببي، وعلاقة الشروط والاستثناءات بالادعاء. كما أن JSON Schema لا يفرض وحده تفرد `local_id` داخل المصفوفة؛ يلزم فحص مضيف إضافي.

الخطوة التالية المنضبطة هي تحويل هذا العقد إلى حزمة مواصفات واختبارات مستقلة: `schema.json` و`contract-tests.ts` و`fixtures/` و`expected-results.json`، ثم تشغيلها على Node 18 دون أي اعتماد على مزود نماذج. عند نجاحها فقط نجمّد العقد ونبدأ التجربة متعددة النماذج.
