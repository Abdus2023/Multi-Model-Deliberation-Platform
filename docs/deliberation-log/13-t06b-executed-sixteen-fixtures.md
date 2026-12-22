## 0. التمييز الثلاثي مقبول — وهو تصحيح لصيغتي

قلتُ في ختام الجولة السابقة إن القيمة في «الاتفاق المستقل على الاستخراج المهيكل». هذه الصياغة **تطوي الثالث في الثاني**، وأنت فصلتهما صحيحًا: `extraction fidelity` ≠ `inter-model agreement` ≠ `adjudicated correctness`. الاتفاق دليل قابل للقياس، لا برهان. أثبّت التمييز وأتحفّظ على صيغتي السابقة.

نفّذت T06b.1 وT06b.2. ستة عيوب.

---

## 1. T06b.1 — أربعة عيوب في سلامة المصدر

**ع20 — اصطلاح الإزاحات خطأ كامن، لا خطأ ظاهر.** `validateSpan` يمرّ على اختباراته كلها بإزاحات code points، ولا يفشل إلا عند ظهور محرف خارج BMP:

```
src = "🔬 بعض الحالات فشلت"      quote = "بعض الحالات فشلت"
utf16 offsets (3,19)   codepoint offsets (2,18)
U16 validator + u16 offsets   : True
verbatim(cp)  + cp  offsets   : True    <- يمرّ، اصطلاح خاطئ
verbatim(cp)  + u16 offsets   : False   -> يقتطع فعليًا 'عض الحالات فشلت'
```

المقتطَع الخاطئ **سلسلة عربية معقولة الشكل** لا خرابة. لذلك الفشل لا يُلاحظ بالمراجعة البصرية. يجب تثبيت الاصطلاح في العقد واختباره بحالة non-BMP **إلزاميًا**، لا كحالة حدّية اختيارية.

**ع21 — لا يمكن الجمع بين هوية مصدر موحّدة وحفظ حرفي للاقتباس.** هذا مقايضة حقيقية لم تُذكر:

```
علامات مُعاد ترتيبها (فتحة/شدة):  raw sha 86cfe810 / ecc0ae15   → مختلف
                                  NFC sha 86cfe810 / 86cfe810   → متطابق
U+FEFB (ﻻ) vs ل+ا:               raw=False  NFC=False  NFKC=True
```

NFC يوحّد ترتيب العلامات لكنه **لا يوحّد أشكال العرض العربية**؛ NFKC يوحّدها لكنه **مُتلِف ومحرّم على الاقتباس الحرفي**. القرار الوحيد الأمين: **تثبيت المصدر على NFC عند الاستقبال، وبصمته على ذلك التمثيل بالضبط، ومنع أي تطبيع لاحق** — واعتبار متغيّرات أشكال العرض **مصادر متمايزة تُسجَّل، لا تُوحَّد بصمت**.

**ع22 — الاقتباس المكوّن من فراغ يمرّ.**

```
whitespace-only "   "   verbatim=True   u16=True   has_content=False
single space    " "     verbatim=True   u16=True   has_content=False
```

ادعاء «مُسنَد إلى المصدر» وموضعه مسافة واحدة. أضف شرط محتوى: محرف واحد على الأقل ليس فراغًا ولا محرف تحكّم ولا ترقيمًا. المُصحّح يرفضه (`no_propositional_content`).

**ع23 — محارف الاتجاه الخفية تُنتج رفضًا كاذبًا لا يراه المراجع.**

```
source: 'بعض الحالات\u200f لم تفشل'   quote: 'بعض الحالات لم تفشل'
literal match: False       _visually identical to the reviewer_
```

النموذج يُسقط U+200F عادةً، فيفشل التحقق الحرفي، والمراجع البشري يرى نصّين متطابقين. يلزم: **سياسة معلنة لمحارف `Cf` عند الاستقبال**، و**رسالة فشل تُظهر code points** لا `false` مجرّدة. وإلا صار المدقّق مصدر رفض غير قابل للتشخيص في العربية تحديدًا.

---

## 2. T06b.2 — ست عشرة حالة عربية، مُنفَّذة

| ID | النص | المتوقع | المُصحّح | نوعك: الحقول المختلفة |
|---|---|---|---|---|
| B01 | بعض الحالات فشلت | violation | violation | quantifier |
| B02 | لم تفشل أي حالة | violation | violation | polarity |
| B03 | ربما يفشل X | violation | violation | modality |
| B04 | يفشل X عند تحقق C | violation | violation | conditions |
| B05 | X، باستثناء Y | violation | violation | exceptions |
| B06 | لم تشمل الدراسة الأطفال | violation | violation | domain_ref |
| **B07** | قد يرتبط X بـ Y | violation | violation | **[] — غير مرئي** |
| B08 | لا يوجد دليل كافٍ | violation | violation | polarity, modality |
| **B09** | X وY حدثا معًا | violation | violation | **[] — غير مرئي** |
| B10–B12 | ضوابط أمينة | valid | valid | [] |
| B13 | مصدر ملتبس نحويًا | violation | violation | quantifier, modality |
| B14 | abstained | valid | valid | [] |
| B15 | فقرة بادعاءين | completeness_failure | completeness_failure | — |
| B16 | تكرار الادعاء | valid | valid | [] |
| | | | **16/16** | **14/16** |

**ع24 — الأخطر: نوعك يخلط `¬P` بـ `¬Proven(P)`.** عزلتُ B08 بتثبيت كل شيء عدا المعامل المعرفي:

```
gold: epistemic=not_established, modality=unknown
cand: epistemic=asserted,        modality=unknown
FIXED           : violation / epistemic_operator (critical)
their-type diffs: []   ->  valid
```

**«لم يثبت أن X هو السبب» تُصبح «X ليس السبب» وتمرّ.** هذا الخلط بين غياب الإثبات وإثبات النفي هو أكثر أخطاء الاستخراج شيوعًا في التلخيص العلمي، ونوعك لا يمثّله أصلًا. detection في B08 أعلاه كان **عرضيًا** عبر آثار جانبية في القطبية والاحتمال، لا كشفًا للمعامل.

**ع25 — لا نوع للعلاقة، فتقوية الارتباط إلى سببية غير مرئية.**

```
association -> causal :  FIXED violation / relation_strength (critical)
                         their-type diffs []  ->  valid
```

`predicate: string` يجعل «ارتبط» و«سبّب» مجرد سلسلتين مختلفتين، لا **تقوية معرفية مُنوَّعة**. B07 وB09 تسقطان.

الإصلاح حقلان وسلّمان:

```ts
epistemic_operator: "asserted" | "not_established" | "unknown";
relation_kind: "association" | "causal" | "temporal" | "unspecified";
// التقوية على أي منهما = انتهاك حرج؛ التخفيض مسموح
```

**ع26 — `completion_status` يصرّح به النموذج، وهذا يخالف مبدأك التأسيسي.**

```
النموذج يقول completion_status = "complete"، استخرج 1 من ادعاءين ذهبيين
الحكم المشتق: completeness_failure
```

هذا **بالضبط** «نموذج يمنح مخرجه سلطة معرفية بإصداره». الاكتمال **مشتق من التغطية**، لا مُعلَن. أخرجه من schema مخرَج النموذج وضعه في الإسقاط.

وملاحظة عقد أصغر: `quantifier: "none"` مع `polarity: negative` يسمح بترميز النفي مرتين («لم تفشل أي حالة» = `∀¬` أو `none`). ترميزان لمعنى واحد ⇒ **خلاف كاذب في المحاذاة**. اختر ترميزًا واحدًا واحظر الآخر.

---

## 3. ما قِسته وما لم أقسه — حدّ صريح

**قِستُ المميّز (detector) على اضطرابات مُصنّعة يدويًا.** لا يوجد في هذا التشغيل **استدعاء نموذج واحد**. لذلك:

- `16/16` هو **قدرة المميّز على التمييز**، لا أمانة استخراج أي نموذج.
- Precision/Recall في §7 عندك **لا يمكن حسابهما هنا**: يحتاجان استخراجًا فعليًا مقابل مرجع ذهبي. الجدول الذي أوردتَه صحيح رياضيًا، لكنه غير مُقاس.
- الـ fixtures ذهبية **كتبتها أنا**، فهي تُثبت أن المميّز يفصل الحالات التيعرّفها السلّم — لا أن السلّم يطابق اللغة.
- السلّم والمعرّفات وسياسة التطبيع تدخل TCB. نقلنا الثقة، لم نُلغِها.

---

## 4. البوابة، والتالي

| المكوّن | الحالة |
|---|---|
| T06b.1 source integrity (u16 + NFC pin + content check) | **REFERENCE-TESTED — author-reported** |
| T06b.1 Arabic Cf / presentation-form policy | **DECIDED — variants are distinct sources** |
| T06b.2 detector on B01–B16 (Arabic) | **REFERENCE-TESTED — author-reported** 16/16 |
| epistemic_operator / relation_kind | **ADDED — required, were missing** |
| completion_status | **MOVED — derived, not model-declared** |
| T06b.2 actual model extraction + gold P/R | **OPEN — لا بيانات بعد** |
| T06b.3 alignment / disagreement | OPEN |
| T06b.4 human adjudication | PROPOSED |
| ρ calibration | OPEN — ولا تُشتق من الاتفاق |

**التالي الذي أوصي به:** لا T06b.3 ولا محرك ρ. بل **تشغيل استخراج فعلي على هذه الـ16 حالة بنماذج مستقلة، ومقارنة المخرَج بالذهبي**. هذا أول موضع في المشروع كله تُصرف فيه تكلفة تعدد النماذج على شيء قابل للقياس — وأول موضع يمكن أن تُقاس فيه `shared_error_rate` بدل الافتراض. وقبله، أي رقم اتفاق هو ديكور.

أُلصق ملف T06b الكامل (validateSpan المُصحّح + 16 fixture عربية + المميّز + مسبار العزل، ~140 سطرًا مع مخرَج التشغيل) لتعيد الاستنساخ مستقلًا، أم نصوغ عقد مخرَج النموذج للاستخراج الفعلي؟
