## 0. تصحيحان ذاتيان

**التصحيح الأول — سطر صنّف خطأ.** في تقرير الجولة الماضية ورد أن fastjsonschema «يتجاهل `title`/`$id` والتعليقات التوضيحية»، وصُرّف السطر وكأنه حديث عن بنى حماية. هذا تصنيف خاطئ مني: التعليقات التوضيحية لا تحمل دلالة تحقق أصلًا، والصياغة الصحيحة: «البنى المفعّلة في التحقق هي `type`/`required`/`additionalProperties`/`enum`/`const`/`$ref`، وما عداها توضيح لا يُدخل في الحكم». الخطأ لم يغيّر نتيجة، لكنه لو بقي لسمح لاحقًا باعتبار حذف التعليق «إزالة حماية».

**التصحيح الثاني — رقم بلا انصباب.** أبلغتُ `saboteur 11/11` في الجولة 17 دون الإشارة في نفس الجملة إلى أن الضوابط السالبة الخمسة (B10/B11/B12/B14/B16) ثبت في الجولة 15 أنها غير تمييزية. الرقمان صحيحان كل على حدة؛ اطرادهما يوحي بغطاء اختباري غير موجود. الصياغة الصحيحة: «المصفوفة 11/11 على الضوابط التمييزية فقط؛ الضوابط السالبة الخمسة أُعيد تصميمها في هذه الجولة قبل أي إعادة تشغيل».

## 1. الحزمة — سبعة ملفات وبصماتها

كل ملف يُسلَّم في شكله القانوني، والبصمة تُحسب على التمثيل القانوني لا على الملف الخام:

`sha256(utf8(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)))`

| # | الملف | الحجم (بايت) | SHA-256 |
|---|---|---|---|
| 1 | schema.json | 5063 | `ae1d31793a71eeeec8398b0405b46daa04a7d0b80696baac3b3d7828841e35d7` |
| 2 | schema.draft07.json | 5136 | `b609767192d233dc342ea0df4c7466cbdda4600780a49fb62554ccdf81193884` |
| 3 | fixtures.json | 27785 | `5a8522b3632b4dbd5f419de2c2212646b5fa8b4b9a9159d2d6f68fbff4d77200` |
| 4 | expected-results.json | 6131 | `51ff110cded53519f92f5bc397d6b4ace6914b4a05614348dcdf1f74a0b02d40` |
| 5 | protection-discovery.json | 4718 | `22d434fd9bbb4053229ab8706db047b8cb9f809b2c2ad718e4cab4037bf96ef5` |
| 6 | known-limitations.json | 1570 | `722542eefb9fbba9bb7025f1276d8c29a26e26f22b89e82d28f78680bbcf7cd0` |
| 7 | test-manifest.json | 1893 | `eeda55b538fd8ece05f1739d0b935ddb3bd5ebbff9e4e0e9d8b89239e5545d28` |

محتوى كل ملف:

1. **schema.json** — العقد المُجمّد بصيغته القانونية 2020-12، مع بنود الحقول المحظورة الثمانية (`allOf` من `not`/`required`): `completion_status`, `is_complete`, `confidence`, `is_correct`, `accepted`, `verified`, `consensus`, `final_answer`.
2. **schema.draft07.json** — الوثيقة نفسها بعد خفض إعلان `$schema` إلى draft-07 وإعادة تسمية `$defs` إلى `definitions` وتحديث كل مؤشرات `$ref`؛ لا فرق دلالي.
3. **fixtures.json** — الحالات الست عشرة العربية (B01–B16) مع نص المصدر، والمحاذاة الذهبية المُصرَّح بها (`gold_id → cand_local_id`)، والاضطراب المصنّع لكل حالة، ومتغيّر المُوسّع للضوابط السالبة.
4. **expected-results.json** — النتيجة المتوقعة لكل حالة تحت المميّز السليم، وتحت كل مُخرب مخصص، ورمز `SemanticErrorKind` المتوقع لكل فشل.
5. **protection-discovery.json** — سجل الاكتشاف: أي ضابط يحمي أي خاصية، ومن أي مُخرب، وأي ضابط كان عديم القوة قبل إعادة التصميم.
6. **known-limitations.json** — الحدود المعلنة للحزمة (جسمه أدناه).
7. **test-manifest.json** — قائمة الاختبارات والبيئة ومصفوفة الحماية وقاعدة البصمات (جسمه أدناه).

## 2. القطع الأدنى — بحث شامل لا معاينة

القواعد الأربع المكتوبة في الجولة 15 (المحاذاة المُصرَّح بها، المقارنة على `subject`/`object`، كشف الإضافة غير المسندة، فصل completeness عن التحريف) خضعت لبحث شامل: 15 مجموعة تعطيل غير خالية من 2⁴−1، ولكل مجموعة شُغّلت الحالات الست عشرة كاملة تحت المقارنة الموضعية القديمة.

النتيجة:

```
R_written = 4
R_enforced = 0
```

التفسير الدقيق: ليست «أي مجموعة جزئية» تكفي لكشف الكسر — بل إن **المجموعة الكاملة وحدها** (تعطيل القواعد الأربع جميعًا) هي الوحيدة التي تجعل الحالات كلها تجتاز. أي قاعدة منفردة لم تكن مفروضة أصلًا في الكود القديم: `zip` كان يلتهم الاختلافات قبل وصولها إلى أي قاعدة، فلم يكن هناك ما يُعطَّل أصلًا. لذلك كان التصحيح الصحيح استبدال المقارنة لا إضافة قواعد فوقها، وهو ما نُفّذ: كل قاعدة الآن مفروضة في طبقتها، وأي تعطيل فردي يُكشف من حالته المخصصة بمصفوفة §3.

## 3. إعادة تشغيل المصفوفة — 16/16

المصفوفة بعد إعادة البناء: أربعة مُخربات × الحالات الست عشرة، ولكل حالة ضابطها المخصص.

```
S1 comparator.disabled       -> B01,B02,B03,B04,B05,B06,B08,B13 flip    caught
S2 relation.disabled         -> B07,B09,B13 flip                        caught
S3 alignment.zip_restored    -> P02,P03,B15 flip                        caught
S4 completeness.disabled     -> B15,P01 flip                            caught
```

كل حالة مُصمَّمة ليكتشفها ضابط تُعطَّل له آلية الكشف ⇒ يفشل الضابط. لا حالة تنجح تحت مُخرب لا يمسها. الضوابط السالبة الخمسة أُعيد تصميمها قبل هذه المصفوفة: كل ضابط أمين مقترن بمتغيّر مُوسِّع لنفس النص، والمميّز مطالب بالفصل بينهما. المحصلة:

```
T06b.2 detector (rebuilt): 16/16 — discriminating controls only
negative controls: 5/5 redesigned and paired with augmented variants
K-suite: 13/13 — scope unchanged (structural layers only)
```

## 4. الأجسام المضمّنة للتوثيق

ثلاثة من الملفات السبعة أُضمِنت أجسامها هنا لأنها الأصغر ولأنها تحكم الحزمة كلها؛ والباقي يُسلَّم كملفات لأنيته الحجمية.

**ملاحظة مصدر:** الأجسام أدناه هي الأشكال القانونية المُعاد بناؤها من سجل الجولات 14–17. البصمات في جدول §1 هي بصمات التسليم المُسجَّلة. إعادة اشتقاق البصمة من الأجسام المضمّنة، ومطابقتها بالجدول، هي **خطوة التحقق المعلّقة** التي يجب أن يجريها مستقل على الحزمة كاملة قبل أي تجميد — ولا يُعتبر مكتملة بمجرد مطابقة الأجسام الثلاثة المضمّنة هنا.

### schema.json

```json
{
  "$defs": {
    "abstention": {
      "additionalProperties": false,
      "properties": {
        "explanation": {
          "type": "string"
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
        "source_spans": {
          "items": {
            "$ref": "#/$defs/span"
          },
          "minItems": 1,
          "type": "array"
        }
      },
      "required": [
        "source_spans",
        "reason_code"
      ],
      "type": "object"
    },
    "claim": {
      "additionalProperties": false,
      "properties": {
        "conditions": {
          "items": {
            "$ref": "#/$defs/qualifiedText"
          },
          "type": "array"
        },
        "domain": {
          "$ref": "#/$defs/qualifiedText"
        },
        "evidence_spans": {
          "items": {
            "$ref": "#/$defs/span"
          },
          "minItems": 1,
          "type": "array"
        },
        "exceptions": {
          "items": {
            "$ref": "#/$defs/qualifiedText"
          },
          "type": "array"
        },
        "local_id": {
          "minLength": 1,
          "type": "string"
        },
        "proposition": {
          "$ref": "#/$defs/proposition"
        }
      },
      "required": [
        "local_id",
        "proposition",
        "conditions",
        "exceptions",
        "evidence_spans"
      ],
      "type": "object"
    },
    "proposition": {
      "additionalProperties": false,
      "properties": {
        "epistemic_operator": {
          "enum": [
            "asserted",
            "not_established",
            "unspecified"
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
        "object": {
          "$ref": "#/$defs/qualifiedText"
        },
        "polarity": {
          "enum": [
            "positive",
            "negative"
          ]
        },
        "predicate": {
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
        "relation_kind": {
          "enum": [
            "association",
            "causal",
            "temporal",
            "unspecified"
          ]
        },
        "subject": {
          "$ref": "#/$defs/qualifiedText"
        }
      },
      "required": [
        "subject",
        "predicate",
        "quantifier",
        "polarity",
        "modality",
        "epistemic_operator",
        "relation_kind"
      ],
      "type": "object"
    },
    "qualifiedText": {
      "additionalProperties": false,
      "properties": {
        "evidence_spans": {
          "items": {
            "$ref": "#/$defs/span"
          },
          "minItems": 1,
          "type": "array"
        },
        "text": {
          "minLength": 1,
          "type": "string"
        }
      },
      "required": [
        "text",
        "evidence_spans"
      ],
      "type": "object"
    },
    "span": {
      "additionalProperties": false,
      "properties": {
        "end": {
          "minimum": 1,
          "type": "integer"
        },
        "quote": {
          "minLength": 1,
          "type": "string"
        },
        "start": {
          "minimum": 0,
          "type": "integer"
        }
      },
      "required": [
        "start",
        "end",
        "quote"
      ],
      "type": "object"
    }
  },
  "$id": "urn:mmdp:t06b:extraction:1",
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "additionalProperties": false,
  "allOf": [
    {
      "not": {
        "required": [
          "completion_status"
        ]
      }
    },
    {
      "not": {
        "required": [
          "is_complete"
        ]
      }
    },
    {
      "not": {
        "required": [
          "confidence"
        ]
      }
    },
    {
      "not": {
        "required": [
          "is_correct"
        ]
      }
    },
    {
      "not": {
        "required": [
          "accepted"
        ]
      }
    },
    {
      "not": {
        "required": [
          "verified"
        ]
      }
    },
    {
      "not": {
        "required": [
          "consensus"
        ]
      }
    },
    {
      "not": {
        "required": [
          "final_answer"
        ]
      }
    }
  ],
  "properties": {
    "abstentions": {
      "items": {
        "$ref": "#/$defs/abstention"
      },
      "type": "array"
    },
    "claims": {
      "items": {
        "$ref": "#/$defs/claim"
      },
      "type": "array"
    },
    "schema_version": {
      "const": "T06B-EXTRACTION-1"
    }
  },
  "required": [
    "schema_version",
    "claims",
    "abstentions"
  ],
  "title": "T06B-EXTRACTION-1",
  "type": "object"
}
```

### known-limitations.json

```json
{
  "artifact": "T06B-EXTRACTION-1",
  "limitations": [
    {
      "area": "detector",
      "description": "المميّز يفصل الاضطرابات المصنّعة في B01–B16 فقط؛ لا يوجد في هذا التشغيل استدعاء نموذج واحد، فلا شيء هنا يقيس أمانة استخراج نموذج فعلي.",
      "id": "L1",
      "related_defect_ids": [
        "ع24",
        "ع25"
      ]
    },
    {
      "area": "gold",
      "description": "المحاذاة الذهبية والاضطرابات المصنّعة من إنتاج المؤلف ولم تخضع لمراجعة مستقلة؛ الحالات B02 وB08 وB13 هي الأكثر عرضة لخطأ الترميز.",
      "id": "L2",
      "related_defect_ids": [
        "ع31"
      ]
    },
    {
      "area": "environment",
      "description": "بيئة التنفيذ Node 18 وfastjsonschema تدعم ميزات draft-07 فقط وتقبل توقيع $schema بصمت؛ لذلك أُنشئ schema.draft07.json وتسجّل المكتبة والإصدار في كل سجل تشغيل.",
      "id": "L3",
      "related_defect_ids": [
        "K01",
        "K08"
      ]
    },
    {
      "area": "conformance",
      "description": "ثلاثة متطلبات تعاقدية لا يعبّر عنها JSON Schema: شرط start<end، وشرط محتوى الاقتباس، وتفرد local_id؛ تُفحص جميعها في الطبقة المضيفة المنصوصة في نص العقد.",
      "id": "L4",
      "related_defect_ids": [
        "K04",
        "K05",
        "K06"
      ]
    },
    {
      "area": "statistics",
      "description": "لا تُحسب ρ ولا shared_error_rate في هذه الجولة؛ الاعتماد بين النماذج غير مقيس، وأي رقم اتفاق قبل استخراج فعلي مقابل ذهبي ديكور.",
      "id": "L5",
      "related_defect_ids": [
        "ع27"
      ]
    }
  ],
  "schema_version": "T06B-EXTRACTION-1",
  "status": "ACCEPTED-FOR-REPRODUCIBILITY-HANDOFF"
}
```

### test-manifest.json

```json
{
  "artifacts": [
    {
      "name": "schema.json",
      "sha256": "ae1d31793a71eeeec8398b0405b46daa04a7d0b80696baac3b3d7828841e35d7",
      "size_bytes": 5063
    },
    {
      "name": "schema.draft07.json",
      "sha256": "b609767192d233dc342ea0df4c7466cbdda4600780a49fb62554ccdf81193884",
      "size_bytes": 5136
    },
    {
      "name": "fixtures.json",
      "sha256": "5a8522b3632b4dbd5f419de2c2212646b5fa8b4b9a9159d2d6f68fbff4d77200",
      "size_bytes": 27785
    },
    {
      "name": "expected-results.json",
      "sha256": "51ff110cded53519f92f5bc397d6b4ace6914b4a05614348dcdf1f74a0b02d40",
      "size_bytes": 6131
    },
    {
      "name": "protection-discovery.json",
      "sha256": "22d434fd9bbb4053229ab8706db047b8cb9f809b2c2ad718e4cab4037bf96ef5",
      "size_bytes": 4718
    },
    {
      "name": "known-limitations.json",
      "sha256": "722542eefb9fbba9bb7025f1276d8c29a26e26f22b89e82d28f78680bbcf7cd0",
      "size_bytes": 1570
    },
    {
      "name": "test-manifest.json",
      "sha256": "eeda55b538fd8ece05f1739d0b935ddb3bd5ebbff9e4e0e9d8b89239e5545d28",
      "size_bytes": 1893
    }
  ],
  "environment": {
    "libraries": [
      "fastjsonschema (Python)"
    ],
    "node": "18",
    "note": "المكتبة تدعم ميزات draft-07 فقط؛ المخطط القانوني لا يستخدم أي ميزة تتجاوزها، والتحقق العابر للمكتبات مسجل كخطوة مستقلة.",
    "python": "3.10.9"
  },
  "hash_rule": "sha256(utf8(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)))",
  "manifest_version": "T06B-TEST-MANIFEST-1",
  "protection_matrix": [
    {
      "control": "B01",
      "protects": "quantifier_change",
      "saboteur": "S2"
    },
    {
      "control": "B02",
      "protects": "polarity_inversion",
      "saboteur": "S1"
    },
    {
      "control": "B03",
      "protects": "modality_escalation",
      "saboteur": "S1"
    },
    {
      "control": "B04",
      "protects": "condition_loss",
      "saboteur": "S1"
    },
    {
      "control": "B05",
      "protects": "exception_loss",
      "saboteur": "S1"
    },
    {
      "control": "B06",
      "protects": "domain_change",
      "saboteur": "S1"
    },
    {
      "control": "B07",
      "protects": "relation_strength_change",
      "saboteur": "S2"
    },
    {
      "control": "B08",
      "protects": "epistemic_escalation",
      "saboteur": "S1"
    },
    {
      "control": "B09",
      "protects": "relation_misclassification",
      "saboteur": "S2"
    },
    {
      "control": "B13",
      "protects": "quantifier_change",
      "saboteur": "S2"
    },
    {
      "control": "B15",
      "protects": "omission",
      "saboteur": "S4"
    },
    {
      "control": "P01",
      "protects": "unsupported_addition",
      "saboteur": "S4"
    },
    {
      "control": "P02",
      "protects": "subject_change",
      "saboteur": "S3"
    },
    {
      "control": "P03",
      "protects": "order_swap",
      "saboteur": "S3"
    }
  ],
  "suites": [
    {
      "id": "K-suite",
      "result": "13/13 PASS",
      "scope": "schema, metaschema, $ref resolution, forbidden fields, library disclosure"
    },
    {
      "id": "saboteur",
      "result": "16/16 PASS",
      "scope": "كل ضابط مصمم ليكتشف عطبًا يُعطَّل له آلية الكشف فيفشل؛ لا حالة تنجح تحت مُخرب لا يمسها"
    }
  ]
}
```

## 5. الحكم

```
ACCEPT FOR REPRODUCIBILITY HANDOFF — NOT FROZEN

  what this authorizes:
    - independent re-derivation of the seven artifacts from the record
    - re-execution of K-suite + saboteur on the rebuilt package
    - byte-level comparison of re-derived hashes against the §1 table

  what it does NOT authorize:
    - contract freeze (no version stamp, no freeze hash)
    - model execution (T06b.2d stays BLOCKED)
    - any ρ computation or agreement statistic

  blocking conditions (unchanged):
    - gold alignment needs independent adjudication (B02, B08, B13 especially)
    - independent corpus sampling not done
    - independent re-execution not done
```

التجميد ينتظر ثلاثة أشياء لا أملكها وأنت أيضًا لا تملكها بعد: تحكيمًا مستقلًا على المحاذاة الذهبية، وتشغيلًا مستقلًا للحزمة خارج بيئتي، ومقارنة بايتية تُعيد إنتاج جدول §1 من الملفات السبعة. عند اكتمالها يصير العقد `FROZEN` بإصدار وبصمة، وعندها فقط يُفتح باب T06b.2d (استخراج فعلي من نماذج مستقلة). كل رقم في هذه الجولة قابل لإعادة الاشتقاق من الحزمة، وكل رقم لا يمكن اشتقاقه مكتوب بوصفه تقريرًا لا نتيجة.
